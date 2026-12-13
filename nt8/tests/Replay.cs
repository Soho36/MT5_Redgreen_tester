// Test-only event source. Compile with the actual strategy using verify_nt8_independent.py.
// This file must stay OUTSIDE NinjaTrader's Custom tree. It replaces only the NT8 API surface
// used by the strategy, and models the project's zero-spread MT5 minute-OHLC fills.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Threading;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Strategies;

namespace System.Windows.Media { public enum Brushes { DodgerBlue, DarkOrange } }
namespace NinjaTrader.Gui { public enum DashStyleHelper { Dash } }
namespace NinjaTrader.Core
{
    static class Globals
    {
        public static class GeneralOptions
        {
            public static TimeZoneInfo TimeZoneInfo = System.TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");
        }
    }
}

namespace NinjaTrader.Cbi
{
    public enum Provider { Simulator, Playback, Other }
    public enum OrderState { Working, Filled, Cancelled, Rejected }
    public enum OrderType { StopMarket, Market }
    public enum ErrorCode { NoError }
    public enum MarketPosition { Flat, Long, Short }
    public enum TimeInForce { Gtc }
    public class Instrument
    {
        public string Name = "MNQ";
        public Instrument MasterInstrument { get { return this; } }
    }
    public class Account { public Provider Provider; }
    public class Position { public MarketPosition MarketPosition; }
    public class Order
    {
        public string Name, FromEntrySignal;
        public OrderType OrderType;
        public double Price;
    }
    public class Execution { public Order Order; }
}

namespace NinjaTrader.Data
{
    public enum BarsPeriodType { Minute }
    public class BarsPeriod { public BarsPeriodType BarsPeriodType; public int Value = 30; }
    public class Bars
    {
        public Bars TradingHours { get { return this; } }
        public string Name = "CME US Index Futures ETH";
    }
    public class SessionIterator
    {
        private static readonly Dictionary<int, int> Cutoffs = new Dictionary<int, int>();
        private static readonly TimeZoneInfo Chicago = TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");
        public static DateTime ToApp(DateTime time)
        {
            return TimeZoneInfo.ConvertTime(time, Chicago, Core.Globals.GeneralOptions.TimeZoneInfo);
        }
        public DateTime ActualSessionEnd;
        public SessionIterator(Bars bars) {}
        public static int Day(DateTime d) { return d.Year * 10000 + d.Month * 100 + d.Day; }
        public static void ReadCalendar(string file)
        {
            string[] lines = File.ReadAllText(file).Split('{');
            string[] days = lines[1].Split('}')[0].Split(',');
            string[] minutes = lines[2].Split('}')[0].Split(',');
            for (int i = 0; i < days.Length; i++) Cutoffs.Add(int.Parse(days[i]), int.Parse(minutes[i]));
        }

        // Give the script the same last M30 slot MT5 used. The production iterator reads ETH hours.
        public bool GetNextSession(DateTime stamp, bool includeEnd)
        {
            DateTime ct = TimeZoneInfo.ConvertTime(stamp, Core.Globals.GeneralOptions.TimeZoneInfo, Chicago);
            DateTime day = ct.AddHours(8).AddTicks(-1).Date;
            int minute;
            if (!Cutoffs.TryGetValue(Day(day), out minute)) minute = 1410;
            ActualSessionEnd = ToApp(day.AddMinutes(minute + 30 - 480));
            return includeEnd;
        }
    }
}

namespace NinjaTrader.NinjaScript.DrawingTools
{
    public static class Draw
    {
        public static void HorizontalLine(Strategy owner, string tag, bool auto, double level,
            System.Windows.Media.Brushes brush, Gui.DashStyleHelper dash, int width)
        {
            owner.Threshold(tag, level);
        }
    }
}

namespace NinjaTrader.NinjaScript
{
    public enum State { SetDefaults, Configure, DataLoaded, Historical, Realtime, Terminated }
    public enum Calculate { OnEachTick }
    public enum EntryHandling { UniqueEntries }
    public enum SetOrderQuantity { Strategy }
    public enum StopTargetHandling { PerEntryExecution }
    public enum StartBehavior { WaitUntilFlat }
    public enum RealtimeErrorHandling { StopCancelClose }
    public enum CalculationMode { Price }
    public sealed class NinjaScriptPropertyAttribute : Attribute {}
}

namespace NinjaTrader.NinjaScript.Strategies
{
    public abstract class Strategy
    {
        protected string Name, Description;
        protected int BarsRequiredToTrade, EntriesPerDirection, ExitOnSessionCloseSeconds;
        protected bool IsOverlay, IsExitOnSessionCloseStrategy;
        protected Calculate Calculate;
        protected EntryHandling EntryHandling;
        protected SetOrderQuantity SetOrderQuantity;
        protected StopTargetHandling StopTargetHandling;
        protected StartBehavior StartBehavior;
        protected RealtimeErrorHandling RealtimeErrorHandling;
        protected TimeInForce TimeInForce;
        protected State State;
        protected readonly BarsPeriod BarsPeriod = new BarsPeriod();
        protected readonly Bars Bars = new Bars();
        protected readonly Instrument Instrument = new Instrument();
        protected readonly Position Position = new Position(), PositionAccount = new Position();
        protected readonly Account Account = new Account();
        protected readonly object ChartControl = new object();
        protected const double TickSize = 0.25;
        protected int CurrentBar = -1;
        protected bool IsFirstTickOfBar;
        protected readonly DateTime[] Time = new DateTime[2];
        protected readonly double[] Open = new double[2], High = new double[2], Low = new double[2], Close = new double[2];

        protected abstract void OnStateChange();
        protected abstract void OnBarUpdate();
        protected abstract void OnOrderUpdate(Order order, double limit, double stop, int qty, int filled,
            double avg, OrderState state, DateTime time, ErrorCode error, string comment);
        protected abstract void OnExecutionUpdate(Execution execution, string id, double price, int qty,
            MarketPosition side, string orderId, DateTime time);

        private sealed class Slot
        {
            public Order Buy, Stop;
            public double Low, Entry, Threshold;
            public long Submitted, Entered;
            public int Completed;
        }
        private readonly Slot red = new Slot(), green = new Slot();
        private static readonly DateTime Epoch = new DateTime(1970, 1, 1);
        private TextWriter ledger = TextWriter.Null;
        private long now;
        private double ask, cash, peak, maxDD;
        private bool deferCancel, deferStopCancel;
        private Order delayed;
        private double spread, entrySlippage;
        private DateTime chartTime;
        private string lastMessage;
        private int currentSlot = -1;

        private static void Check(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }
        private Slot Lookup(string name)
        {
            Check(name == "RTL" || name == "GG", "Unknown entry " + name);
            return name == "RTL" ? red : green;
        }
        protected double GetCurrentAsk() { return ask; }
        protected void Print(string message) { lastMessage = message; }
        protected void CloseStrategy(string reason) { throw new Exception(reason + " " + lastMessage); }
        protected void TriggerCustomEvent(Action<object> callback, object arg) { callback(arg); }
        public void Threshold(string tag, double value) { Lookup(tag.Split(' ')[0]).Threshold = value; }
        protected void RemoveDrawObject(string tag) { Threshold(tag, double.NaN); }

        private void Update(Order order, OrderState state)
        {
            OnOrderUpdate(order, 0, order.Price, 1, state == OrderState.Filled ? 1 : 0, 0,
                          state, chartTime, ErrorCode.NoError, "");
        }

        protected void SetStopLoss(string name, CalculationMode mode, double stop, bool simulated)
        {
            Slot s = Lookup(name);
            Check(s.Buy == null && s.Stop == null && !simulated, "Changed protection before cancellation");
            s.Low = stop;
        }
        protected Order EnterLongStopMarket(int series, bool persistent, int qty, double price, string name)
        {
            Slot s = Lookup(name);
            Check(series == 0 && persistent && qty == 1 && s.Buy == null && s.Stop == null &&
                  s.Low > 0 && s.Low < price && price > ask && State == State.Realtime, "Invalid " + name + " entry");
            s.Submitted = now;
            s.Buy = new Order {Name = name, OrderType = OrderType.StopMarket, Price = price};
            Update(s.Buy, OrderState.Working);
            return s.Buy;
        }
        protected void CancelOrder(Order order)
        {
            Slot s = Lookup(order.Name);
            Check(s.Buy == order, "Wrong cancellation");
            if (deferCancel) { delayed = order; return; }
            s.Buy = null;
            Update(order, OrderState.Cancelled);
        }
        protected Order ExitLong(int series, int qty, string name, string from)
        {
            Check(series == 0 && qty == 1 && name.StartsWith(from + " "), "Wrong market exit");
            Order market = new Order {Name = name, FromEntrySignal = from, OrderType = OrderType.Market};
            Update(market, OrderState.Working);
            Sell(Lookup(from), market, Close[0], name.Substring(from.Length + 1));
            return market;
        }

        private void Execute(Order order, double price, MarketPosition side)
        {
            Update(order, OrderState.Filled);
            Position.MarketPosition = red.Stop != null || green.Stop != null ? MarketPosition.Long : MarketPosition.Flat;
            OnExecutionUpdate(new Execution {Order = order}, "", price, 1, side, "", chartTime);
        }
        private void Sell(Slot s, Order order, double price, string reason)
        {
            Check(s.Stop != null && s.Threshold > s.Entry, "Missing stop or close threshold");
            if (order != s.Stop)
            {
                if (deferStopCancel) delayed = s.Stop;
                else Update(s.Stop, OrderState.Cancelled);
            }
            double gross = (price - s.Entry) * 2;
            cash += gross - 0.51;
            ledger.WriteLine(string.Join("\t", order.FromEntrySignal, s.Submitted, s.Entered, s.Entry, s.Low,
                s.Threshold.ToString("R"), now, price, reason, 1, gross, gross - 1.02));
            s.Stop = null;
            s.Completed++;
            Execute(order, price, MarketPosition.Short);
        }
        private void Match(Slot s, double price)
        {
            if (s.Stop != null && price <= s.Stop.Price)
                Sell(s, s.Stop, s.Stop.Price, "sl");
            if (s.Buy == null || price < s.Buy.Price) return;
            Order buy = s.Buy;
            s.Buy = null;
            s.Entered = now;
            s.Entry = buy.Price + entrySlippage;
            cash -= 0.51;
            s.Stop = new Order {Name = "Stop loss", FromEntrySignal = buy.Name, Price = s.Low, OrderType = OrderType.StopMarket};
            Update(s.Stop, OrderState.Working);
            Execute(buy, s.Entry, MarketPosition.Long);
        }

        private void Change(State state)
        {
            State = state;
            OnStateChange();
        }
        private void Start(Provider provider)
        {
            Account.Provider = provider;
            Change(State.SetDefaults);
            Change(State.Configure);
            Change(State.DataLoaded);
            Change(State.Historical);
        }

        private void Tick(int minute, int second, double price, int firstDay = 0)
        {
            now = (long)minute * 60 + second;
            Close[0] = price;
            ask = price + spread;
            IsFirstTickOfBar = currentSlot != minute / 30;
            if (IsFirstTickOfBar)
            {
                currentSlot = minute / 30;
                CurrentBar++;
                chartTime = Epoch.AddMinutes(currentSlot * 30);
                Time[0] = SessionIterator.ToApp(chartTime.AddMinutes(30 - 480));
                Open[1] = Open[0]; High[1] = High[0]; Low[1] = Low[0]; Close[1] = lastPrice;
                Open[0] = High[0] = Low[0] = price;
                if (State == State.Historical && SessionIterator.Day(chartTime) >= firstDay)
                    Change(State.Realtime);
            }
            High[0] = Math.Max(High[0], price);
            Low[0] = Math.Min(Low[0], price);
            lastPrice = price;
            Match(red, price);
            Match(green, price);
            OnBarUpdate();
            double equity = cash + (red.Stop == null ? 0 : (price - red.Entry) * 2)
                                 + (green.Stop == null ? 0 : (price - green.Entry) * 2);
            peak = Math.Max(peak, equity);
            maxDD = Math.Max(maxDD, peak - equity);
        }
        private double lastPrice;

        private void Replay(string source, int firstDay, string target)
        {
            Start(Provider.Playback);
            ((RTL_GG_Independent)this).PrintDetails = false;
            using (var input = new BinaryReader(File.OpenRead(source)))
            using (ledger = File.CreateText(target))
            {
                ledger.WriteLine("strategy\tsubmitted\tentry_time\tfill\tsl\ttarget\texit_time\texit_price\treason\tlots\tgross\tnet");
                while (input.BaseStream.Position < input.BaseStream.Length)
                {
                    int minute = input.ReadInt32();
                    Tick(minute, 0, input.ReadDouble(), firstDay);
                    Tick(minute, 20, input.ReadDouble(), firstDay);
                    Tick(minute, 40, input.ReadDouble(), firstDay);
                    Tick(minute, 59, input.ReadDouble(), firstDay);
                }
            }
            Check(red.Buy == null && green.Buy == null && red.Stop == null && green.Stop == null, "Orders at end");
            Console.WriteLine("EQUITY {0:F2} {1:F2}", cash, maxDD);
        }

        private static Strategy RedSignal(int minute)
        {
            Strategy s = new RTL_GG_Independent();
            s.Start(Provider.Simulator);
            s.Tick(minute, 0, 100);
            s.Tick(minute, 20, 110);
            s.Tick(minute, 40, 94);
            s.Tick(minute, 59, 97);
            return s;
        }

        private static Strategy DelayedReplacement(int minute)
        {
            Strategy s = RedSignal(minute);
            s.Tick(minute + 30, 0, 98);
            s.Tick(minute + 30, 20, 101);
            s.Tick(minute + 30, 40, 95);
            s.Tick(minute + 30, 59, 96);
            s.deferCancel = true;
            s.Tick(minute + 60, 0, 97);
            Check(s.delayed != null && s.red.Buy == s.delayed && s.red.Low == 94, "Replacement raced cancel");
            return s;
        }

        private static void ExpectRefusal(Provider provider, MarketPosition position)
        {
            Strategy s = new RTL_GG_Independent();
            s.Start(provider);
            s.PositionAccount.MarketPosition = position;
            try { s.Change(State.Realtime); }
            catch (InvalidOperationException) { return; }
            throw new Exception("Unsafe startup allowed");
        }

        private static void SmokeTests()
        {
            ExpectRefusal(Provider.Other, MarketPosition.Flat);
            ExpectRefusal(Provider.Simulator, MarketPosition.Long);
            int day = (int)(new DateTime(2025, 5, 2) - Epoch).TotalMinutes;
            int m = day + 600;
            Strategy s = RedSignal(m);
            s.spread = 0.25;
            s.Tick(m + 30, 0, 109.75);
            Check(s.red.Buy == null, "Stop at the ask");

            s = RedSignal(m);
            s.entrySlippage = 0.5;
            s.Tick(m + 30, 0, 98);
            s.Tick(m + 30, 20, 111);
            Check(s.red.Stop.Price == 94 && s.red.Threshold == 112.15, "Threshold did not use slipped fill");

            s = DelayedReplacement(m);
            s.Tick(m + 60, 20, 110);
            Check(s.red.Stop.Price == 94 && s.red.Threshold == 111.6 && s.red.Buy == null,
                  "Old fill inherited replacement levels");

            s = DelayedReplacement(m);
            s.Tick(m + 60, 20, 102);
            s.Tick(m + 60, 40, 98);
            s.deferCancel = false;
            s.CancelOrder(s.delayed);
            Check(s.red.Buy == null, "Rearmed after a missed breakout");

            s = RedSignal(day + 1350);
            s.Tick(day + 1380, 0, 98);
            s.deferCancel = true;
            s.Tick(day + 1410, 0, 98);
            Check(s.delayed != null, "Missing cutoff cancel");
            s.Tick(day + 1410, 20, 110);
            Check(s.red.Completed == 1 && s.red.Stop == null && s.red.Buy == null, "Late fill escaped flatten");

            s = RedSignal(m);
            s.Tick(m + 30, 0, 98);
            s.Tick(m + 30, 20, 112);
            Check(s.red.Stop != null && s.red.Completed == 0, "Intrabar exit");
            s.deferStopCancel = true;
            s.Tick(m + 60, 0, 112);
            s.Tick(m + 60, 20, 113);
            s.Tick(m + 60, 40, 109);
            s.Tick(m + 90, 0, 108);
            Check(s.red.Completed == 1 && s.delayed != null && s.red.Buy == null, "Reused a protected signal");
            s.Update(s.delayed, OrderState.Cancelled);
            Check(s.red.Buy.Price == 113 && s.red.Low == 109, "Failed to release a retired stop");

            // In March the US and European daylight saving transitions differ.
            // The first eligible ETH bar opens at 17:00 CT, which can be midnight in Tallinn.
            Core.Globals.GeneralOptions.TimeZoneInfo = TimeZoneInfo.FindSystemTimeZoneById("FLE Standard Time");
            int march = (int)(new DateTime(2025, 3, 12) - Epoch).TotalMinutes;
            s = RedSignal(march - 30);
            s.Tick(march + 60, 0, 98);
            Check(s.red.Buy != null, "First evening entry skipped with a different NT time zone");
            s.Tick(march + 1410, 0, 98);
            Check(s.red.Buy == null, "Cutoff missed with a different NT time zone");
            Console.WriteLine("Passed startup, spread, slipped fill, replacement, cutoff, delayed stop and time zone checks");
        }

        public static void Main(string[] args)
        {
            Thread.CurrentThread.CurrentCulture = CultureInfo.InvariantCulture;
            if (args.Length == 0) { SmokeTests(); return; }
            SessionIterator.ReadCalendar(args[3]);
            Strategy script = new RTL_GG_Independent();
            script.Replay(args[0], int.Parse(args[1]), args[2]);
        }
    }
}
