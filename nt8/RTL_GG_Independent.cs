// RTL 0.1R + GG 1R. One MNQ or NQ contract per enabled signal, simulation only.
// Copy just this file to NinjaTrader 8/bin/Custom/Strategies. See nt8/README.md.
using System;
using System.ComponentModel.DataAnnotations;
using System.Windows.Media;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.Gui;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class RTL_GG_Independent : Strategy
    {
        private sealed class Leg
        {
            public readonly string Name;
            public readonly bool Enabled, Green;
            public readonly double Multiple;
            public Order Pending, Protection;
            public bool Submitting, Cancelling, Queued, Open, Exiting, StopFilling;
            public string FlattenReason;
            public double NextHigh, NextLow, Stop, Entry, Threshold;

            public Leg(string name, bool enabled, bool green, double multiple)
            {
                Name = name;
                Enabled = enabled;
                Green = green;
                Multiple = multiple;
            }
        }

        private Leg rtl, gg;
        private SessionIterator sessions;
        private DateTime sessionEnd, previousDay;
        private TimeZoneInfo chicago;
        private bool running;
        private int lastBar;

        [NinjaScriptProperty]
        [Display(Name = "Enable RTL", GroupName = "Independent entries", Order = 1)]
        public bool EnableRTL { get; set; }

        [NinjaScriptProperty, Range(0.001, 100.0)]
        [Display(Name = "RTL exit R", GroupName = "Independent entries", Order = 2)]
        public double RTLExitR { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Enable GG", GroupName = "Independent entries", Order = 3)]
        public bool EnableGG { get; set; }

        [NinjaScriptProperty, Range(0.001, 100.0)]
        [Display(Name = "GG exit R", GroupName = "Independent entries", Order = 4)]
        public double GGExitR { get; set; }

        [NinjaScriptProperty, Range(0.0, double.MaxValue)]
        [Display(Name = "Max candle points (0 disables)", GroupName = "Independent entries", Order = 5)]
        public double MaxSignalPoints { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Show close thresholds", GroupName = "Display", Order = 1)]
        public bool ShowThresholds { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "Print fills and skipped orders", GroupName = "Display", Order = 2)]
        public bool PrintDetails { get; set; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "RTL_GG_Independent";
                Description = "Simulation only. Independent M30 red and green high breakouts. One contract each.";
                EnableRTL = EnableGG = ShowThresholds = PrintDetails = true;
                RTLExitR = 0.1;
                GGExitR = 1.0;
                MaxSignalPoints = 200.0;
                IsOverlay = true;
            }
            if (State == State.SetDefaults || State == State.Configure)
            {
                Calculate = Calculate.OnBarClose;
                BarsRequiredToTrade = 1;
                EntriesPerDirection = 1;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                EntryHandling = EntryHandling.UniqueEntries;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                StartBehavior = StartBehavior.WaitUntilFlat;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                TimeInForce = TimeInForce.Gtc;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
            }
            if (State == State.DataLoaded)
            {
                if (BarsPeriod.BarsPeriodType != BarsPeriodType.Minute || BarsPeriod.Value != 30 ||
                    (Instrument.MasterInstrument.Name != "MNQ" && Instrument.MasterInstrument.Name != "NQ") ||
                    Bars.TradingHours.Name != "CME US Index Futures ETH")
                    throw new InvalidOperationException("Use MNQ or NQ, 30 Minute, CME US Index Futures ETH.");

                if ((!EnableRTL && !EnableGG) || !(RTLExitR > 0) || !(GGExitR > 0) || !(MaxSignalPoints >= 0))
                    throw new InvalidOperationException("Enable at least one leg and check the R and range inputs.");

                rtl = new Leg("RTL", EnableRTL, false, RTLExitR);
                gg = new Leg("GG", EnableGG, true, GGExitR);
                chicago = TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");
                sessions = new SessionIterator(Bars);
                previousDay = sessionEnd = DateTime.MinValue;
                lastBar = -1;
                running = false;
            }
            if (State == State.Realtime)
            {
                if (!IsSimulator())
                    throw new InvalidOperationException("RTL_GG_Independent requires the local simulator or Playback.");
                if (PositionAccount.MarketPosition != MarketPosition.Flat || Position.MarketPosition != MarketPosition.Flat)
                    throw new InvalidOperationException("Start flat on this contract.");
                running = true;
                Print(Name + " ready. Waiting for the first tick of the next M30 bar.");
            }
            if (State == State.Terminated)
                running = false;
        }

        private bool IsSimulator()
        {
            return Account != null && (Account.Provider == Provider.Simulator || Account.Provider == Provider.Playback);
        }

        private void Halt(string reason)
        {
            if (!running) return;
            running = false;
            Print(Name + " halted. " + reason);
            if (State == State.Realtime && IsSimulator())
                CloseStrategy("RTL_GG safety exit");
        }

        protected override void OnBarUpdate()
        {
            if (!running || State != State.Realtime || CurrentBar < 1 || !IsFirstTickOfBar || CurrentBar == lastBar)
                return;
            lastBar = CurrentBar;
            if (!IsSimulator() || Position.MarketPosition == MarketPosition.Short)
            {
                Halt("Unexpected account or position.");
                return;
            }

            // NT minute stamps are bar ends. A shortened final holiday bar also
            // triggers the cutoff, even if it is less than 30 minutes long.
            if (Time[0] > sessionEnd)
            {
                if (!sessions.GetNextSession(Time[0], true) || sessions.ActualSessionEnd < Time[0])
                {
                    Halt("Cannot determine the session end.");
                    return;
                }
                sessionEnd = sessions.ActualSessionEnd;
            }
            DateTime stamp = DateTime.SpecifyKind(Time[0], DateTimeKind.Unspecified);
            DateTime clock = TimeZoneInfo.ConvertTime(stamp, Core.Globals.GeneralOptions.TimeZoneInfo, chicago)
                .AddMinutes(480 - 30);
            bool rollover = previousDay != DateTime.MinValue && previousDay != clock.Date;
            previousDay = clock.Date;
            if (rollover)
            {
                Flatten(rtl, "fallback");
                Flatten(gg, "fallback");
            }
            int minute = clock.Hour * 60 + clock.Minute;
            if (minute >= 1410 || Time[0] >= sessionEnd)
            {
                Flatten(rtl, "flatten");
                Flatten(gg, "flatten");
                return;
            }
            double width = High[1] - Low[1];
            bool eligible = minute >= 60 && width >= TickSize && (MaxSignalPoints == 0 || width <= MaxSignalPoints);
            Decide(rtl, eligible);
            Decide(gg, eligible);
        }

        private void Decide(Leg leg, bool eligible)
        {
            if (!running || !leg.Enabled || leg.Exiting || leg.FlattenReason != null) return;
            if (leg.Open)
            {
                if (Close[1] >= leg.Threshold) Sell(leg, "target");
                return; // A qualifying exit consumes this bar for this leg.
            }

            if (!eligible)
            {
                leg.Queued = false;
                CancelEntry(leg);
                return;
            }
            if (leg.Green ? Close[1] <= Open[1] : Close[1] >= Open[1]) return;
            leg.NextHigh = High[1];
            leg.NextLow = Low[1];
            leg.Queued = true;
            if (leg.Pending != null) CancelEntry(leg);
            else Arm(leg);
        }

        private void CancelEntry(Leg leg)
        {
            if (leg.Pending == null || leg.Cancelling) return;
            leg.Cancelling = true;
            CancelOrder(leg.Pending);
        }

        // Do not change the resting order's stop while a cancel can still lose
        // to a fill. Only a confirmed zero-fill cancel permits a replacement.
        private void Arm(Leg leg)
        {
            if (!running || State != State.Realtime || !IsSimulator() || !leg.Queued ||
                leg.Pending != null || leg.Protection != null || leg.Open || leg.Exiting ||
                leg.Submitting || leg.FlattenReason != null) return;
            leg.Queued = false;
            double ask = GetCurrentAsk();
            // An asynchronous cancel may have allowed a breakout and retrace.
            if (!(ask > 0 && leg.NextHigh > ask && leg.NextHigh > High[0]))
            {
                if (PrintDetails) Print(leg.Name + " skipped. Missing ask or high already reached.");
                return;
            }
            leg.Stop = leg.NextLow;
            SetStopLoss(leg.Name, CalculationMode.Price, leg.Stop, false);
            leg.Submitting = true;
            Order submitted = EnterLongStopMarket(0, true, 1, leg.NextHigh, leg.Name);
            // Playback can deliver OnOrderUpdate and even the execution before return.
            if (leg.Submitting)
            {
                leg.Submitting = false;
                leg.Pending = submitted;
                if (submitted == null) Halt(leg.Name + " entry was ignored.");
            }
        }

        private void Flatten(Leg leg, string reason)
        {
            if (!running) return;
            leg.Queued = false;
            if (leg.Pending != null)
            {
                leg.FlattenReason = reason;
                CancelEntry(leg);
            }
            if (leg.Open) Sell(leg, reason);
        }

        private void Sell(Leg leg, string reason)
        {
            if (!running || !leg.Open || leg.Exiting || leg.StopFilling) return;
            leg.Exiting = true;
            // Keep the managed stop until NT closes this specific entry.
            if (ExitLong(0, 1, leg.Name + " " + reason, leg.Name) == null && leg.Open)
                Halt(leg.Name + " market exit was ignored.");
        }

        private Leg FindLeg(string signal)
        {
            return signal == rtl.Name ? rtl : signal == gg.Name ? gg : null;
        }

        protected override void OnOrderUpdate(Order order, double limitPrice, double stopPrice,
            int quantity, int filled, double averageFillPrice, OrderState orderState, DateTime time,
            ErrorCode error, string comment)
        {
            if (!running || order == null) return;
            if (orderState == OrderState.Rejected || error != ErrorCode.NoError)
            {
                Halt(order.Name + " order error " + error);
                return;
            }
            Leg leg = FindLeg(order.Name);
            if (leg == null)
            {
                leg = FindLeg(order.FromEntrySignal);
                if (leg == null) return;
                if (order.OrderType == OrderType.StopMarket)
                {
                    // A market exit can execute before its old stop is cancelled.
                    // Keep the signal reserved until the old protection is terminal.
                    if (orderState == OrderState.Cancelled)
                    {
                        if (order != leg.Protection) return;
                        leg.Protection = null;
                        if (leg.Open && !leg.Exiting) Halt(leg.Name + " protective stop cancelled.");
                        else if (leg.Queued) TriggerCustomEvent(o => Arm(leg), null);
                    }
                    else
                    {
                        if (leg.Protection != null && order != leg.Protection)
                        {
                            Halt(leg.Name + " duplicate protective stop.");
                            return;
                        }
                        leg.Protection = order;
                        if (orderState == OrderState.Filled) leg.StopFilling = true;
                    }
                }
                else if (orderState == OrderState.Cancelled && leg.Open)
                    Halt(leg.Name + " market exit cancelled.");
                return;
            }
            if (leg.Submitting)
            {
                leg.Pending = order;
                leg.Submitting = false;
            }
            if (order != leg.Pending || orderState != OrderState.Cancelled || filled != 0) return;
            leg.Pending = null;
            leg.Cancelling = false;
            leg.FlattenReason = null;
            if (leg.Queued)
                TriggerCustomEvent(o => Arm(leg), null);
        }

        protected override void OnExecutionUpdate(Execution execution, string executionId, double price,
            int quantity, MarketPosition marketPosition, string orderId, DateTime time)
        {
            if (!running) return;
            Order order = execution.Order;
            // marketPosition describes the execution side. Check net strategy exposure separately.
            if (order == null || quantity != 1 || Position.MarketPosition == MarketPosition.Short)
            {
                Halt("Unexpected execution. Check the simulator position.");
                return;
            }
            Leg leg = FindLeg(order.Name);
            if (leg != null)
            {
                if (leg.Open || order != leg.Pending || price <= leg.Stop)
                {
                    Halt(leg.Name + " unexpected entry fill.");
                    return;
                }
                leg.Pending = null;
                leg.Queued = leg.Cancelling = false;
                leg.Open = true;
                leg.Entry = price;
                leg.Threshold = price + leg.Multiple * (price - leg.Stop);
                if (PrintDetails)
                    Print(time + " " + leg.Name + " buy " + price + " stop " + leg.Stop + " close threshold " + leg.Threshold);
                if (ShowThresholds && ChartControl != null)
                    Draw.HorizontalLine(this, leg.Name + " threshold", false, leg.Threshold,
                        leg.Green ? Brushes.DodgerBlue : Brushes.DarkOrange, DashStyleHelper.Dash, 2);
                // A fill racing the end-of-session cancellation must also leave.
                if (leg.FlattenReason != null) Sell(leg, leg.FlattenReason);
                return;
            }

            leg = FindLeg(order.FromEntrySignal);
            if (leg == null || !leg.Open || (order.OrderType == OrderType.StopMarket && order != leg.Protection))
            {
                Halt("Unmatched exit or session safety close. Check the simulator position.");
                return;
            }
            if (order == leg.Protection)
            {
                leg.Protection = null;
                leg.StopFilling = false;
                if (leg.Exiting)
                {
                    Halt(leg.Name + " stop filled during market exit.");
                    return;
                }
            }
            leg.Open = leg.Exiting = false;
            leg.FlattenReason = null;
            if (PrintDetails)
                Print(time + " " + leg.Name + " " + order.Name + " sell " + price + " points " + (price - leg.Entry));
            if (ShowThresholds && ChartControl != null) RemoveDrawObject(leg.Name + " threshold");
        }
    }
}
