using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.Runtime.InteropServices;
using Avalonia.Controls;

namespace InputDelay;

/// <summary>Records when raw mouse reports arrive, only during a test and only while this window has focus.</summary>
public sealed class MouseReports
{
    [StructLayout(LayoutKind.Sequential)]
    struct RawDevice { public ushort Page, Usage; public uint Flags; public nint Target; }

    [DllImport("user32.dll", SetLastError = true)]
    static extern bool RegisterRawInputDevices(in RawDevice device, uint count, uint size);

    const uint WmInput = 0x00FF, Remove = 1;
    readonly List<double> times = [];
    readonly nint window;
    long started;
    bool on;

    public MouseReports(TopLevel top)
    {
        window = top.TryGetPlatformHandle()!.Handle;
        Win32Properties.AddWndProcHookCallback(top, (nint h, uint msg, nint w, nint l, ref bool handled) =>
        {
            if (msg == WmInput && on) times.Add(Stopwatch.GetElapsedTime(started).TotalSeconds);
            return 0;
        });
    }

    public void Start()
    {
        times.Clear();
        Register(0, window);
        started = Stopwatch.GetTimestamp();
        on = true;
    }

    public IReadOnlyList<double> Stop()
    {
        on = false;
        Register(Remove, 0);
        return times;
    }

    static void Register(uint flags, nint target)
    {
        var mouse = new RawDevice { Page = 1, Usage = 2, Flags = flags, Target = target };
        if (!RegisterRawInputDevices(mouse, 1, (uint)Marshal.SizeOf<RawDevice>())) throw new Win32Exception();
    }
}
