using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Text;

namespace WorldSearch
{
    // A retained character/colour surface.  Frames are committed in one native call.
    public sealed class Stage
    {
        [StructLayout(LayoutKind.Sequential)] private struct Cell { public ushort Ch, Attr; }
        [StructLayout(LayoutKind.Sequential)] private struct Coord { public short X, Y; }
        [StructLayout(LayoutKind.Sequential)] private struct Rect { public short Left, Top, Right, Bottom; }
        [DllImport("kernel32.dll")] private static extern IntPtr GetStdHandle(int nStdHandle);
        [DllImport("kernel32.dll", SetLastError = true)] private static extern bool WriteConsoleOutputW(
            IntPtr hConsoleOutput, [In] Cell[] lpBuffer, Coord dwBufferSize,
            Coord dwBufferCoord, ref Rect lpWriteRegion);

        private readonly Cell[] cells;
        public readonly int Width;
        public readonly int Height;

        public Stage(int width, int height)
        {
            if (width < 1 || height < 1) throw new ArgumentOutOfRangeException();
            Width = width; Height = height; cells = new Cell[width * height]; Clear();
        }

        public void Clear()
        {
            for (int i = 0; i < cells.Length; i++) { cells[i].Ch = ' '; cells[i].Attr = 0; }
        }

        public void Put(int x, int y, char ch, ConsoleColor color)
        {
            if (x < 0 || x >= Width || y < 0 || y >= Height) return;
            int n = y * Width + x; cells[n].Ch = ch; cells[n].Attr = (ushort)color;
        }

        public void Text(int x, int y, string text, ConsoleColor color)
        {
            if (text == null) return;
            for (int i = 0; i < text.Length; i++) Put(x + i, y, text[i], color);
        }

        public void Center(int y, string text, ConsoleColor color)
        {
            if (text == null) return;
            Text((Width - text.Length) / 2, y, text, color);
        }

        public ConsoleColor InkAt(int x, int y)
        {
            if (x < 0 || x >= Width || y < 0 || y >= Height) throw new ArgumentOutOfRangeException();
            return (ConsoleColor)cells[y * Width + x].Attr;
        }

        public void Display()
        {
            if (Width > short.MaxValue || Height > short.MaxValue) throw new InvalidOperationException("Console is too large.");
            short x = (short)(Console.WindowLeft + Math.Max(0, (Console.WindowWidth - Width) / 2));
            short y = (short)(Console.WindowTop + Math.Max(0, (Console.WindowHeight - Height) / 2));
            Rect area = new Rect { Left = x, Top = y, Right = (short)(x + Width - 1), Bottom = (short)(y + Height - 1) };
            Coord size = new Coord { X = (short)Width, Y = (short)Height };
            if (!WriteConsoleOutputW(GetStdHandle(-11), cells, size, new Coord(), ref area))
                throw new Win32Exception(Marshal.GetLastWin32Error());
        }

        public override string ToString()
        {
            StringBuilder output = new StringBuilder((Width + 1) * Height);
            for (int y = 0; y < Height; y++)
            {
                for (int x = 0; x < Width; x++) output.Append((char)cells[y * Width + x].Ch);
                output.AppendLine();
            }
            return output.ToString();
        }
    }
}
