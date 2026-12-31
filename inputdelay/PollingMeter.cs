using System;
using System.Collections.Generic;
using System.Linq;

namespace InputDelay;

/// <summary>Turns the arrival times of mouse reports into a polling rate.</summary>
public static class PollingMeter
{
    const double Window = 0.25;
    static readonly int[] Standard = [125, 250, 500, 1000, 2000, 4000, 8000];

    /// <summary>Hz, or null when the mouse did not move enough to tell. Times are in seconds, ascending.</summary>
    public static int? Measure(IReadOnlyList<double> times)
    {
        if (times.Count < 40) return null;
        // A mouse reports only while it moves, so the busiest windows show its real rate.
        // The second busiest skips a burst that a stall delivered all at once.
        var counts = times.GroupBy(t => (int)((t - times[0]) / Window))
            .Select(g => g.Count()).OrderDescending().ToList();
        if (counts.Count < 4) return null;
        var hz = counts[1] / Window;
        var nearest = Standard.MinBy(s => Math.Abs(s - hz));
        return Math.Abs(nearest - hz) <= nearest * 0.15 ? nearest : (int)Math.Round(hz);
    }

    public static string Advice(int hz) => hz switch
    {
        < 450 => "This is your biggest win. Set your mouse to 1000 Hz in its own software, if it goes that high.",
        < 900 => "Good. If your mouse supports 1000 Hz, its own software can cut this wait more.",
        _ => "Your mouse is already fast. Nothing to fix here.",
    };
}
