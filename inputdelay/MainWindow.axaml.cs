using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using Avalonia;
using Avalonia.Controls;
using Avalonia.Input;
using Avalonia.Interactivity;
using Avalonia.Layout;
using Avalonia.Media;

namespace InputDelay;

public partial class MainWindow : Window
{
    static readonly (string Name, string Hex)[] Colors =
    [
        ("White", "#F4F4F6"), ("Red", "#FF3B4E"), ("Orange", "#FF9428"), ("Yellow", "#FFE234"), ("Green", "#2BE57F"),
        ("Cyan", "#22D9F2"), ("Blue", "#4B86FF"), ("Purple", "#A565FF"), ("Pink", "#FF35C8"),
    ];

    // Label, key, width in key units. Physical keys, so other layouts still light the right spot.
    static readonly (string, PhysicalKey, double)[][] Rows =
    [
        [("Esc", PhysicalKey.Escape, 1), ("1", PhysicalKey.Digit1, 1), ("2", PhysicalKey.Digit2, 1), ("3", PhysicalKey.Digit3, 1), ("4", PhysicalKey.Digit4, 1), ("5", PhysicalKey.Digit5, 1), ("6", PhysicalKey.Digit6, 1), ("7", PhysicalKey.Digit7, 1), ("8", PhysicalKey.Digit8, 1), ("9", PhysicalKey.Digit9, 1), ("0", PhysicalKey.Digit0, 1), ("-", PhysicalKey.Minus, 1), ("=", PhysicalKey.Equal, 1), ("Back", PhysicalKey.Backspace, 2)],
        [("Tab", PhysicalKey.Tab, 1.5), ("Q", PhysicalKey.Q, 1), ("W", PhysicalKey.W, 1), ("E", PhysicalKey.E, 1), ("R", PhysicalKey.R, 1), ("T", PhysicalKey.T, 1), ("Y", PhysicalKey.Y, 1), ("U", PhysicalKey.U, 1), ("I", PhysicalKey.I, 1), ("O", PhysicalKey.O, 1), ("P", PhysicalKey.P, 1), ("[", PhysicalKey.BracketLeft, 1), ("]", PhysicalKey.BracketRight, 1), ("\\", PhysicalKey.Backslash, 1.5)],
        [("Caps", PhysicalKey.CapsLock, 1.75), ("A", PhysicalKey.A, 1), ("S", PhysicalKey.S, 1), ("D", PhysicalKey.D, 1), ("F", PhysicalKey.F, 1), ("G", PhysicalKey.G, 1), ("H", PhysicalKey.H, 1), ("J", PhysicalKey.J, 1), ("K", PhysicalKey.K, 1), ("L", PhysicalKey.L, 1), (";", PhysicalKey.Semicolon, 1), ("'", PhysicalKey.Quote, 1), ("Enter", PhysicalKey.Enter, 2.25)],
        [("Shift", PhysicalKey.ShiftLeft, 2.25), ("Z", PhysicalKey.Z, 1), ("X", PhysicalKey.X, 1), ("C", PhysicalKey.C, 1), ("V", PhysicalKey.V, 1), ("B", PhysicalKey.B, 1), ("N", PhysicalKey.N, 1), ("M", PhysicalKey.M, 1), (",", PhysicalKey.Comma, 1), (".", PhysicalKey.Period, 1), ("/", PhysicalKey.Slash, 1), ("Shift", PhysicalKey.ShiftRight, 2.75)],
        [("Ctrl", PhysicalKey.ControlLeft, 1.25), ("Win", PhysicalKey.MetaLeft, 1.25), ("Alt", PhysicalKey.AltLeft, 1.25), ("", PhysicalKey.Space, 6.25), ("Alt", PhysicalKey.AltRight, 1.25), ("Win", PhysicalKey.MetaRight, 1.25), ("Menu", PhysicalKey.ContextMenu, 1.25), ("Ctrl", PhysicalKey.ControlRight, 1.25)],
    ];

    static readonly IBrush Cap = Brush.Parse("#FBF7F6"), CapText = Brush.Parse("#3A2A2D"), Shell = Brush.Parse("#E3DAD9");
    readonly Dictionary<PhysicalKey, Border> keys = [];
    readonly Dictionary<MouseButton, Border> buttons = [];
    readonly TextBlock hzText = new() { FontSize = 24, FontWeight = FontWeight.Bold, Foreground = CapText, TextAlignment = TextAlignment.Center, Width = 124 };
    readonly WindowsSystem system = new();
    readonly Tweaker tweaker = new(Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "InputDelay", "originals.json"));
    readonly List<Setting> settings;
    readonly List<Action> refreshers = [];
    Color accent = Color.Parse(Colors[1].Hex);
    MouseReports? reports;

    public MainWindow()
    {
        InitializeComponent();
        BuildDesk();
        BuildSwatches();
        settings = Catalog.Toggles(system);
        foreach (var s in settings) AddToggle(s);
        var delay = Catalog.RepeatDelay(system);
        var speed = Catalog.RepeatSpeed(system);
        settings.AddRange([delay, speed]);
        // Reversed, so that right is always faster.
        AddSlider(delay, 3, v => 3 - v, v => $"about {(v + 1) * 250} ms");
        AddSlider(speed, 31, v => v, v => $"about {2.5 + v * 27.5 / 31:0} per second");

        GlowAmount.ValueChanged += (_, _) => Paint();
        PollButton.Click += async (_, _) => await TestPolling();
        UndoAll.Click += (_, _) => UndoEverything();
        Opened += (_, _) => reports = new MouseReports(this);
        Activated += (_, _) => Refresh();
        Deactivated += (_, _) => LightsOut();
        AddHandler(KeyDownEvent, (_, e) => Light(keys, e.PhysicalKey, true), RoutingStrategies.Tunnel, true);
        AddHandler(KeyUpEvent, (_, e) => Light(keys, e.PhysicalKey, false), RoutingStrategies.Tunnel, true);
        AddHandler(PointerPressedEvent, (_, e) => Light(buttons, Button(e), true), RoutingStrategies.Tunnel, true);
        AddHandler(PointerReleasedEvent, (_, e) => Light(buttons, Button(e), false), RoutingStrategies.Tunnel, true);
        Paint();
        Refresh();
    }

    static MouseButton Button(PointerEventArgs e) => e.GetCurrentPoint(null).Properties.PointerUpdateKind.GetMouseButton();

    // ---- Keyboard and mouse picture ----

    void BuildDesk()
    {
        const double u = 41, gap = 4, pad = 12;
        Place(Desk, new Border { Width = 15 * u + pad * 2 - gap, Height = 5 * u + pad * 2 - gap, CornerRadius = new(14), Background = Shell }, 0, 0);
        for (var r = 0; r < Rows.Length; r++)
        {
            var x = pad;
            foreach (var (label, key, width) in Rows[r])
            {
                var cap = new Border
                {
                    Width = width * u - gap, Height = u - gap, CornerRadius = new(6), Background = Cap,
                    Child = new TextBlock
                    {
                        Text = label, Foreground = CapText, FontSize = label.Length > 1 ? 11 : 14, FontWeight = FontWeight.SemiBold,
                        HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center,
                    },
                };
                keys[key] = cap;
                Place(Desk, cap, x, pad + r * u);
                x += width * u;
            }
        }

        const double mx = 722;
        Place(Desk, new Border { Width = 140, Height = 225, CornerRadius = new(66, 66, 70, 70), Background = Shell }, mx, 0);
        Place(Desk, new Border { Width = 124, Height = 119, CornerRadius = new(8, 8, 62, 62), Background = Cap }, mx + 8, 98);
        AddMouseButton(MouseButton.Left, new(58, 6, 6, 6), 60, mx + 8, 8);
        AddMouseButton(MouseButton.Right, new(6, 58, 6, 6), 60, mx + 72, 8);
        Place(Desk, new Border { Width = 26, Height = 50, CornerRadius = new(13), Background = Shell }, mx + 57, 26);
        buttons[MouseButton.Middle] = new Border { Width = 14, Height = 38, CornerRadius = new(7), Background = CapText, Tag = CapText };
        Place(Desk, buttons[MouseButton.Middle], mx + 63, 32);
        hzText.Text = "? Hz";
        Place(Desk, hzText, mx + 8, 134);
    }

    void AddMouseButton(MouseButton b, CornerRadius radius, double width, double x, double y)
    {
        buttons[b] = new Border { Width = width, Height = 86, CornerRadius = radius, Background = Cap };
        Place(Desk, buttons[b], x, y);
    }

    static void Place(Canvas canvas, Control c, double x, double y)
    {
        Canvas.SetLeft(c, x);
        Canvas.SetTop(c, y);
        canvas.Children.Add(c);
    }

    void Light<T>(Dictionary<T, Border> parts, T part, bool on) where T : notnull
    {
        if (!parts.TryGetValue(part, out var b)) return;
        b.Background = on ? new SolidColorBrush(accent) : b.Tag as IBrush ?? Cap;
        b.BoxShadow = on ? new BoxShadows(new BoxShadow { Blur = 18, Spread = 3, Color = accent }) : default;
        if (b.Child is TextBlock t) t.Foreground = on ? OnAccent() : CapText;
    }

    void LightsOut()
    {
        foreach (var k in keys.Keys) Light(keys, k, false);
        foreach (var b in buttons.Keys) Light(buttons, b, false);
    }

    // ---- Colors ----

    void BuildSwatches()
    {
        foreach (var (name, hex) in Colors)
        {
            var pick = new RadioButton { Content = name, Background = Brush.Parse(hex), IsChecked = name == "Red" };
            pick.Classes.Add("swatch");
            pick.IsCheckedChanged += (_, _) =>
            {
                if (pick.IsChecked != true) return;
                accent = Color.Parse(hex);
                Paint();
            };
            Swatches.Children.Add(pick);
        }
    }

    IBrush OnAccent() => 0.299 * accent.R + 0.587 * accent.G + 0.114 * accent.B > 125 ? Brush.Parse("#1D0A0E") : Brushes.White;

    void Paint()
    {
        Color Mix(Color a, double t) => new(255, (byte)(a.R + (accent.R - a.R) * t), (byte)(a.G + (accent.G - a.G) * t), (byte)(a.B + (accent.B - a.B) * t));
        var black = Color.Parse("#0D080A");
        var glow = GlowAmount.Value / 100;
        Resources["Accent"] = new SolidColorBrush(accent);
        Resources["OnAccent"] = OnAccent();
        Resources["Ground"] = new SolidColorBrush(Mix(black, 0.07));
        Resources["Panel"] = new SolidColorBrush(Mix(black, 0.15));
        Resources["Raised"] = new SolidColorBrush(Mix(black, 0.30));
        Resources["Soft"] = new SolidColorBrush(Mix(Color.Parse("#F1E4E4"), 0.2));
        Glow.Background = new RadialGradientBrush
        {
            Center = new(0.5, 0.62, RelativeUnit.Relative), GradientOrigin = new(0.5, 0.62, RelativeUnit.Relative),
            RadiusX = new(0.62, RelativeUnit.Relative), RadiusY = new(0.95, RelativeUnit.Relative),
            GradientStops = { new(Mix(black, 0.07 + glow * 0.7), 0), new(Mix(black, 0.07 + glow * 0.42), 0.55), new(Mix(black, 0.07), 1) },
        };
    }

    // ---- Setting cards ----

    static Border Panel(Control child)
    {
        var b = new Border { Child = child };
        b.Classes.Add("panel");
        return b;
    }

    static TextBlock Text(string text, string style)
    {
        var t = new TextBlock { Text = text };
        t.Classes.Add(style);
        return t;
    }

    static T At<T>(T c, int column, int row = 0) where T : Control
    {
        Grid.SetColumn(c, column);
        Grid.SetRow(c, row);
        return c;
    }

    void AddToggle(Setting s)
    {
        var state = new TextBlock { FontWeight = FontWeight.SemiBold, Margin = new(0, 6, 0, 0), TextWrapping = TextWrapping.Wrap };
        var act = new Button { VerticalAlignment = VerticalAlignment.Center };
        Cards.Children.Add(Panel(new Grid
        {
            ColumnDefinitions = new("*,Auto"), ColumnSpacing = 16,
            Children = { new StackPanel { Spacing = 3, Children = { Text(s.Title, "title"), Text(s.Detail, "soft"), state } }, At(act, 1) },
        }));
        var undo = false;
        act.Click += (_, _) => Try(s, undo ? () => tweaker.Undo(s) : () => tweaker.Apply(s), undo ? "put back" : "applied");
        refreshers.Add(() =>
        {
            try
            {
                var good = s.IsGood(s.Read());
                undo = tweaker.CanUndo(s) && good;
                state.Text = undo ? "Applied" : good ? "Already set, nothing to do" : "Not set yet";
                act.IsVisible = undo || !good;
                act.Content = undo ? "Undo" : "Apply";
                act.Classes.Set("main", !undo);
                Avalonia.Automation.AutomationProperties.SetName(act, $"{act.Content} {s.Title}");
            }
            catch (Exception e)
            {
                state.Text = e is NotSupportedException ? $"Not available. {e.Message}." : e.Message;
                act.IsVisible = false;
            }
        });
    }

    void AddSlider(Setting s, int max, Func<int, int> flip, Func<int, string> show)
    {
        var value = Text("", "title");
        var slider = new Slider { Maximum = max, TickFrequency = 1, IsSnapToTickEnabled = true, SmallChange = 1, LargeChange = Math.Max(1, max / 4) };
        Avalonia.Automation.AutomationProperties.SetName(slider, s.Title);
        var apply = new Button { Content = "Apply" };
        apply.Classes.Add("main");
        var undo = new Button { Content = "Undo" };
        Sliders.Children.Add(Panel(new StackPanel
        {
            Spacing = 3,
            Children =
            {
                new Grid { ColumnDefinitions = new("*,Auto"), Children = { Text(s.Title, "title"), At(value, 1) } },
                Text(s.Detail, "soft"), slider,
                new StackPanel { Orientation = Orientation.Horizontal, Spacing = 8, HorizontalAlignment = HorizontalAlignment.Right, Children = { undo, apply } },
            },
        }));
        int Picked() => flip((int)Math.Round(slider.Value));
        string? last = null;
        void Update()
        {
            value.Text = show(Picked());
            apply.IsEnabled = last is not null && Picked().ToString() != last;
        }
        slider.ValueChanged += (_, _) => Update();
        apply.Click += (_, _) => Try(s, () => tweaker.Apply(s, Picked().ToString()), "applied");
        undo.Click += (_, _) => Try(s, () => tweaker.Undo(s), "put back");
        refreshers.Add(() =>
        {
            try
            {
                var now = s.Read();
                // Keep a value the user has picked but not applied, unless Windows changed underneath.
                if (now != last) { last = now; slider.Value = flip(int.Parse(now)); }
                undo.IsVisible = tweaker.CanUndo(s);
                Update();
            }
            catch (Exception e) { value.Text = "Not available"; Status.Text = e.Message; apply.IsEnabled = undo.IsVisible = false; }
        });
    }

    void Refresh()
    {
        foreach (var r in refreshers) r();
        try { UndoAll.IsEnabled = settings.Any(tweaker.CanUndo); }
        catch (Exception e) { UndoAll.IsEnabled = false; Status.Text = e.Message; }
    }

    void Try(Setting s, Action change, string done)
    {
        string message;
        try { change(); message = $"{s.Title}: {done}."; }
        catch (Exception e) { message = $"{s.Title}: {e.Message}"; }
        Refresh();
        Status.Text = message;
    }

    void UndoEverything()
    {
        var failed = new List<string>();
        foreach (var s in settings)
            try { tweaker.Undo(s); } catch (Exception e) { failed.Add($"{s.Title}: {e.Message}"); }
        Refresh();
        Status.Text = failed.Count == 0 ? "All your original settings are back." : string.Join(" ", failed);
    }

    // ---- Polling test ----

    async Task TestPolling()
    {
        if (reports is null) return;
        PollButton.IsEnabled = false;
        try
        {
            reports.Start();
            for (var left = 4; left > 0; left--)
            {
                PollText.Text = $"Move your mouse in fast circles. {left}";
                await Task.Delay(1000);
            }
            if (PollingMeter.Measure(reports.Stop()) is { } hz)
            {
                hzText.Text = $"{hz} Hz";
                PollText.Text = $"{hz} Hz: a new position about every {1000.0 / hz:0.##} ms. {PollingMeter.Advice(hz)}";
            }
            else PollText.Text = "Not enough movement to measure. Start again and keep the mouse moving the whole time.";
        }
        catch (Exception e) { PollText.Text = $"The test couldn't run. {e.Message}"; }
        PollButton.IsEnabled = true;
        PollButton.Content = "Test again";
    }
}
