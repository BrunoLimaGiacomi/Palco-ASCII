using System;
using System.IO;
using System.Threading;
using WorldSearch;

internal static class Checks
{
    private static void Assert(bool condition, string message)
    {
        if (!condition) throw new Exception(message);
    }

    private static void Main(string[] args)
    {
        Program.score = Program.LoadScore("score.tsv");
        Assert(Program.score.Count==76, "Cue count changed");
        int total = 0;
        foreach (int width in new[] { 40, 80, 160 })
        {
            int height = width==40 ? 14 : width*5/16;
            var stage = new Stage(width, height);
            for (int i=0; i<2953; i++)
            {
                Program.Render(stage,i*.1,.5+.4*Math.Sin(i),false,false);
                string text = stage.ToString();
                Assert(text.Length==(width+2)*height, "Invalid surface");
                Assert(text.Substring(width+2,(width+2)*(height-5)).Trim().Length>0, "Empty scene");
                Assert(text.Contains("> "), "Missing command");
                total++;
            }
        }
        Console.WriteLine("{0} frames OK",total);
        using (var track = new Program.Playback(null))
        {
            track.Seek(67);
            track.Toggle();
            track.Seek(261.24);
            Assert(track.Paused && track.Now==261.24, "Paused seek");
            track.Toggle();
            Thread.Sleep(50);
            Assert(track.Now>261.24, "Resume");
        }
        if (File.Exists("worldsearch.mp3"))
        {
            using (var track = new Program.Playback("worldsearch.mp3"))
            {
                Assert(track.Level(85)>track.Level(293), "Unexpected amplitude");
                Console.WriteLine("RMS levels OK");
                if (Array.IndexOf(args,"--device")<0) return;
                // The local recording has silence at the end. Exercise the device there.
                track.Seek(292);
                Thread.Sleep(400);
                Assert(track.Now>292 && track.Now<293, "Wave clock");
                track.Toggle();
                track.Seek(293);
                Assert(track.Paused && track.Now==293 && !track.Done, "Paused wave seek");
                track.Toggle();
                Thread.Sleep(400);
                Assert(track.Now>293, "Wave resume");
                track.Seek(292);
                Thread.Sleep(400);
                Assert(track.Now>292 && track.Now<293, "Wave seek");
                Console.WriteLine("Playback OK");
            }
        }
    }
}
