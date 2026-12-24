using System;

namespace WorldSearch
{
    // A deliberately low-tech light show: every mark is a Console character.
    internal static class Art
    {
        private const double Tau = Math.PI * 2.0;

        public static void Draw(Stage s, string key, double t, double progress, double level)
        {
            if (s == null) return;
            string k = (key ?? "overture").ToLowerInvariant();
            if (k == "human" && t > 240) { Stars(s,t,level); Love(s,t,progress,level); Sprites.Draw(s,k,t,progress,level); return; }
            if (k == "table" || k == "eggplant" || k == "cat" || k == "human" ||
                k == "steak" || k == "dog" || k == "tomato") { Sprites.Draw(s, k, t, progress, level); return; }
            Stars(s, t, level);
            if (k == "overture") Overture(s, t, progress, level);
            else if (k == "bubbles") Bubbles(s, t, progress, level);
            else if (k == "memory") Memory(s, t, progress);
            else if (k == "radar") Radar(s, t, progress, level);
            else if (k == "flower") Flower(s, t, progress, level);
            else if (k == "glitch") Glitch(s, t, progress);
            else if (k == "love") Love(s, t, progress, level);
            else if (k == "hunt") Hunt(s, t, progress, level);
            else if (k == "vessel") Vessel(s, t, progress, level);
            else if (k == "cells") Cells(s, t, progress, level);
            else if (k == "finale") Finale(s, t, progress, level);
            else if (k == "end") End(s, t, progress);
            else Overture(s, t, progress, level);
        }

        private static int Top(Stage s) { return 1; }
        private static int Bottom(Stage s) { return Math.Max(1, s.Height - 5); }
        private static int CX(Stage s) { return s.Width / 2; }
        private static int CY(Stage s) { return (Top(s) + Bottom(s)) / 2; }
        private static void P(Stage s, int x, int y, char c, ConsoleColor col)
        {
            if (x >= 0 && x < s.Width && y >= Top(s) && y <= Bottom(s)) s.Put(x, y, c, col);
        }
        private static void T(Stage s, int x, int y, string text, ConsoleColor col)
        {
            if (text == null || y < Top(s) || y > Bottom(s)) return;
            for (int i = 0; i < text.Length; i++) P(s, x + i, y, text[i], col);
        }
        private static double N(int n)
        {
            double v = Math.Sin(n * 12.9898 + 78.233) * 43758.5453;
            return v - Math.Floor(v);
        }
        private static readonly ConsoleColor[] Colors = {
            ConsoleColor.Cyan, ConsoleColor.Magenta, ConsoleColor.Yellow, ConsoleColor.Blue,
            ConsoleColor.Green, ConsoleColor.Red, ConsoleColor.White
        };
        private static ConsoleColor Hue(int i) { return Colors[Math.Abs(i) % Colors.Length]; }
        private static void Line(Stage s, int x0, int y0, int x1, int y1, char c, ConsoleColor col)
        {
            int dx = Math.Abs(x1 - x0), sx = x0 < x1 ? 1 : -1, dy = -Math.Abs(y1 - y0), sy = y0 < y1 ? 1 : -1, e = dx + dy;
            while (true) { P(s, x0, y0, c, col); if (x0 == x1 && y0 == y1) return; int e2 = 2 * e; if (e2 >= dy) { e += dy; x0 += sx; } if (e2 <= dx) { e += dx; y0 += sy; } }
        }
        private static void Stars(Stage s, double t, double level)
        {
            int h = Bottom(s) - Top(s) + 1, count = Math.Max(18, s.Width * h / 30);
            for (int i = 0; i < count; i++)
            {
                int x = (int)((N(i) * s.Width + t * (2 + i % 4)) % s.Width);
                int y = Top(s) + (int)(N(i + 500) * h);
                bool flash = Math.Sin(t * (3 + i % 5) + i) > .94 - level * .08;
                P(s, x, y, flash ? '*' : (i % 3 == 0 ? '.' : '`'), flash ? ConsoleColor.White : (i % 4 == 0 ? ConsoleColor.DarkCyan : ConsoleColor.DarkMagenta));
            }
        }
        private static void Butterfly(Stage s, int cx, int cy, double t, double size, double level)
        {
            double flap = .52 + .48 * Math.Abs(Math.Sin(t*3.2));
            int wide = Math.Max(5, (int)(s.Width * .34 * size * flap));
            int high = Math.Max(3, (int)(Bottom(s) * .40 * size));
            for (int j = -high; j <= high; j++)
            {
                double v = Math.Abs(j) / (double)high;
                double edge = j < 0 ? .39 + .61*Math.Sin(2.18*v) : .39 + .32*Math.Sin(3.37*v);
                double inner = j < 0 ? .78*v*v : .31*v*v;
                for (int i = 1; i <= wide*edge; i++)
                {
                    double u = i/(double)wide;
                    if (u < inner) continue;
                    double vein = Math.Sin(23*Math.Atan2(v, u) + 2*u);
                    double center = j < 0 ? .71 : .41;
                    double spot = Math.Pow((u-center)/.14, 2) + Math.Pow((v-.56)/.22, 2);
                    bool rim = u > edge-.055 || u < inner+.05 || Math.Abs(j)==high;
                    char mark = rim ? '#' : spot<.36 ? '@' : spot<1 ? 'O' :
                        vein>.72 ? '+' : (i+j)%3 == 0 ? '.' : ':';
                    ConsoleColor color = rim ? ConsoleColor.Magenta : spot<.36 ? ConsoleColor.White :
                        spot<1 ? ConsoleColor.Yellow : vein>.72 ? ConsoleColor.Cyan :
                        u+v*.3>.52+level*.12 ? ConsoleColor.Blue : ConsoleColor.DarkMagenta;
                    P(s,cx-i,cy+j,mark,color);
                    P(s,cx+i,cy+j,mark,color);
                }
            }
            for (int y = -high/2; y <= high/2; y++)
                P(s,cx,cy+y,y%2==0 ? '@' : '|',ConsoleColor.Yellow);
            T(s,cx-2,cy-high/2-1,@"\   /",ConsoleColor.White);
            T(s,cx-1,cy-high/2,@"\o/",ConsoleColor.White);
        }

        private static void Overture(Stage s, double t, double p, double level)
        {
            for (int i = 0; i < 96; i++)
            {
                double a = i*Tau/96+t*.6, r = .39+.04*Math.Sin(a*4-t*3)*level;
                P(s,CX(s)+(int)(s.Width*r*Math.Cos(a)),CY(s)+(int)(Bottom(s)*r*Math.Sin(a)),
                    i%8==0 ? '*' : '.',i%8==0 ? ConsoleColor.Yellow : ConsoleColor.DarkCyan);
            }
            Butterfly(s,CX(s),CY(s),t,.58+.49*Math.Min(1,p*3),level);
        }

        private static void Bubbles(Stage s, double t, double p, double level)
        {
            for (int i=0; i<18; i++)
            {
                int r=1+i%3, x=(int)(N(i+20)*(s.Width+8))-4+(int)(Math.Sin(t+i)*3);
                int y=Bottom(s)-(int)((t*(2+i%4)+i*3)%(Bottom(s)+4));
                Circle(s,x,y,r,i%2==0 ? ConsoleColor.Cyan : ConsoleColor.Magenta);
                P(s,x-r,y-r/2,'*',ConsoleColor.White);
            }
            int shift = (int)(s.Width*(.22-.16*p));
            for (int side=-1; side<=1; side+=2)
            {
                int x=CX(s)+side*shift, y=CY(s)+(int)(Math.Sin(t*2)*Bottom(s)*.14*side);
                Circle(s,x,y,Math.Max(3,Bottom(s)/5),side<0 ? ConsoleColor.Yellow : ConsoleColor.Green);
                T(s,x-2,y,side<0 ? "(^.^)" : "(*.*)",ConsoleColor.White);
            }
        }

        private static void Circle(Stage s,int x,int y,int r,ConsoleColor color)
        {
            int count = Math.Max(12, 9*r);
            for (int i=0; i<count; i++)
            {
                double a=Tau*i/count;
                P(s,x+(int)Math.Round(Math.Cos(a)*r*2),y+(int)Math.Round(Math.Sin(a)*r),
                  i%7==0 ? 'o' : '.',color);
            }
        }

        private static void Memory(Stage s, double t, double p)
        {
            int count = s.Width>=70 ? 3 : 2;
            int w = s.Width/count-4, h = Math.Min(Bottom(s)-3, w/2);
            for (int i=0; i<count; i++)
            {
                int x=i*s.Width/count+2;
                int y=CY(s)-h/2+(int)Math.Round(Math.Sin(t*1.7+i*2));
                for (int a=0; a<=w; a++)
                {
                    P(s,x+a,y,'=',ConsoleColor.White);
                    P(s,x+a,y+h,'=',ConsoleColor.White);
                    int peak=(int)(h*(.64+.12*Math.Cos(a*10.0/w+t*.5+i)+.08*Math.Sin(a*.33+i)));
                    for (int b=1; b<h; b++)
                    {
                        double dx=(a-w*(.29+.18*i))/(h*.36), dy=(b-h*(.31+.14*p))/(h*.19);
                        if (a==0 || a==w) P(s,x+a,y+b,'|',ConsoleColor.White);
                        else if (b>=peak) P(s,x+a,y+b,b==peak ? '^' : ':',b==peak ? Hue(i) : ConsoleColor.DarkCyan);
                        else if (dx*dx+dy*dy<1) P(s,x+a,y+b,'#',ConsoleColor.Yellow);
                    }
                }
                T(s,x+w/2-1,y+h,"<3",ConsoleColor.Red);
            }
        }

        private static void Radar(Stage s, double t, double p, double level)
        {
            int cx=CX(s), cy=CY(s), r=Math.Max(3,Math.Min(s.Width/4,cy-1));
            if (t>130)
            {
                for (int x=1; x<s.Width-1; x++)
                {
                    double d = (x-cx)/(double)cx;
                    int y = (int)(r*(.23+.75*level)*Math.Cos(d*2.1)*Math.Sin(14*d-t*4)*Math.Cos(6*d+t));
                    Line(s,x,cy-y,x,cy+y,':',ConsoleColor.DarkMagenta);
                    P(s,x,cy-y,'#',ConsoleColor.Magenta);
                    P(s,x,cy+y,'#',ConsoleColor.Cyan);
                }
                Circle(s,cx,cy,(int)(r*(t%1)),ConsoleColor.Yellow);
                T(s,cx-2,cy,"[<3]",ConsoleColor.White);
                return;
            }
            for (int k=1; k<=3; k++) Circle(s,cx,cy,r*k/3,ConsoleColor.DarkCyan);
            Line(s,cx-r*2,cy,cx+r*2,cy,'-',ConsoleColor.Cyan);
            Line(s,cx,cy-r,cx,cy+r,'|',ConsoleColor.Cyan);
            for (int k=0; k<9; k++)
            {
                double a=t*2.3-(8-k)*.053;
                Line(s,cx,cy,cx+(int)(Math.Cos(a)*r*2),cy+(int)(Math.Sin(a)*r),
                     k==8 ? '#' : '.',k==8 ? ConsoleColor.Green : ConsoleColor.DarkGreen);
            }
            for (int i=0; i<4; i++)
            {
                double b=i*1.71+.3;
                T(s,cx+(int)(Math.Cos(b)*r*1.45)-1,cy+(int)(Math.Sin(b)*r*.72),
                  Math.Cos(b-t*2.3)>.81 ? "<3" : " +",ConsoleColor.Yellow);
            }
        }

        private static void Bloom(Stage s,int x,int y,int r,double a,ConsoleColor color)
        {
            for (int j=-r; j<=r; j++)
            for (int i=-2*r; i<=2*r; i++)
            {
                double theta=Math.Atan2(j,i*.5)+a;
                double d=Math.Sqrt(j*j+i*i*.25)/r, edge=.71+.26*Math.Cos(theta*7);
                if (d>edge) continue;
                bool outline=d>edge-.13;
                P(s,x+i,y+j,d<.25 ? '@' : outline ? '#' : d<.49 ? '+' : ':',
                  d<.25 ? ConsoleColor.Yellow : outline ? color : d<.49 ? ConsoleColor.White : ConsoleColor.DarkMagenta);
            }
        }

        private static void Flower(Stage s, double t, double p, double level)
        {
            int h=Bottom(s);
            if (t>230)
            {
                int n=s.Width>=80 ? 5 : 3;
                for (int i=0; i<n; i++)
                {
                    int x=(2*i+1)*s.Width/(2*n), y=(int)(h*(.45+.15*Math.Sin(i*2+t)));
                    int bend=(int)(Math.Sin(2*t+i)*2);
                    Line(s,x,h,x+bend,y,'|',ConsoleColor.Green);
                    T(s,x-2,(h+y)/2,@"\_|_/",ConsoleColor.Green);
                    Bloom(s,x+bend,y,Math.Max(2,Math.Min(s.Width/n/4,h/4)),t*.4+i,Hue(i));
                }
            }
            else Bloom(s,CX(s),CY(s),Math.Max(3,(int)(h*(.23+.16*Math.Min(1,p*3)+level*.09))),t*.32,ConsoleColor.Magenta);
        }

        private static void Glitch(Stage s,double t,double p)
        {
            for (int i=0; i<s.Width; i+=3)
            {
                int y=(int)(N(i)*Bottom(s)+t*(4+i%7))%(Bottom(s)+6);
                for (int j=0; j<6; j++)
                    P(s,i,y-j,(i+j+y)%2==0 ? '1' : '0',j==0 ? ConsoleColor.White : ConsoleColor.DarkCyan);
            }
            for (int i=0; i<4; i++)
            {
                int x=CX(s)-15+8*i, y=CY(s)+(int)((1-p)*Math.Sin(t*7+i)*3);
                char ch=p>.55+.12*i ? "LOVE"[i] : (char)('A'+(int)(N(i+(int)(t*10))*26));
                T(s,x,y-1,"+-----+",Hue(i));
                T(s,x,y,"|  "+ch+"  |",ConsoleColor.White);
                T(s,x,y+1,"+-----+",Hue(i));
            }
        }

        private static void Love(Stage s,double t,double p,double level)
        {
            int h=Bottom(s);
            double radius=Math.Min(s.Width*.19,h*.37)*(.91+.18*level);
            double split=Math.Max(0,.28-p)*s.Width*.57;
            for (int j=1; j<=h; j++)
            for (int i=0; i<s.Width; i++)
            {
                double x=(Math.Abs(i-CX(s))-split)/(2*radius), y=(CY(s)-j)/radius;
                if (x<0) continue;
                double d=x*x+y*y-1, f=d*d*d-x*x*y*y*y;
                if (f>.025) continue;
                bool spark=Math.Sin(i*.4+j*.62-t*4)>.91;
                P(s,i,j,f>-.014 ? '#' : spark ? '*' : (i+j)%2==0 ? '+' : '.',
                    f>-.014 ? ConsoleColor.Magenta : spark ? ConsoleColor.White :
                    i<CX(s) ? ConsoleColor.Red : ConsoleColor.DarkMagenta);
            }
            if (p>.5) T(s,CX(s)-2,CY(s),"< 3 ",ConsoleColor.Yellow);
        }

        private static void Hunt(Stage s,double t,double p,double level)
        {
            int x=CX(s)+(int)(Math.Sin(t*.91)*s.Width*.13);
            int y=CY(s)+(int)(Math.Cos(t*1.23)*Bottom(s)*.19);
            int sides=4+(int)(p*5);
            for (int i=0; i<11; i++)
            {
                double z=(i+t*3.4)%11/11, r=Bottom(s)*(.06+z*z);
                int px=0, py=0;
                for (int j=0; j<=sides; j++)
                {
                    double a=t*.69+j*Tau/sides+z*2.7;
                    int nx=x+(int)(Math.Cos(a)*r*2.2), ny=y+(int)(Math.Sin(a)*r);
                    if (j>0) Line(s,px,py,nx,ny,i%2==0 ? '+' : '.',Hue(i));
                    px=nx; py=ny;
                }
            }
            T(s,x-2,y,"[<3]",ConsoleColor.White);
        }

        private static void Vessel(Stage s,double t,double p,double level)
        {
            int count=s.Width<60 ? 3 : 5;
            int w=s.Width/(count+2), h=Bottom(s)*2/3;
            for (int i=0; i<count; i++)
            {
                int x=(i+1)*s.Width/(count+1)-w/2,y=CY(s)-h/2;
                int water=y+h-(int)(h*(.14+.54*p+.19*Math.Sin(t*2+i)+.11*level));
                for (int j=0; j<h; j++)
                {
                    P(s,x,y+j,'|',ConsoleColor.White);
                    P(s,x+w,y+j,'|',ConsoleColor.White);
                }
                for (int q=1; q<w; q++)
                {
                    int crest=water+(int)Math.Round(.63*Math.Sin(q*.63+t*4+i));
                    for (int j=crest; j<y+h; j++)
                        P(s,x+q,j,j==crest ? '~' : (q+j)%3==0 ? ':' : '.',Hue(i));
                }
                T(s,x,y+h,"+"+new string('-',w-1)+"+",ConsoleColor.White);
                T(s,x+w/2-1,water-2,"<3",Hue(i));
            }
        }

        private static void Cells(Stage s,double t,double p,double level)
        {
            bool still=(t>=225.24 && t<=226.05) || (t>=227.10 && t<=227.57);
            double clock=still ? 225.24 : t;
            int n=Math.Max(22,s.Width/2);
            double spread=still ? .65 : Math.Sin(p*Math.PI)*.95;
            for (int i=0;i<n;i++)
            {
                double a=i*2.399+clock*.65, d=Math.Sqrt((i+1.0)/n)*(3+spread*Math.Min(s.Width/3,22));
                int x=CX(s)+(int)(Math.Cos(a)*d*2), y=CY(s)+(int)(Math.Sin(a)*d);
                Circle(s,x,y,i%5==0 ? 2 : 1,Hue(i));
            }
        }

        private static void Finale(Stage s,double t,double p,double level)
        {
            for (int b=0;b<7;b++)
            {
                double age=(t*.73+b*.43)%1;
                int x=(int)(N(b+11)*(s.Width-10))+5, y=2+(b%3)*Bottom(s)/4;
                for (int i=0;i<27;i++)
                {
                    double a=Tau*i/27+b, r=Bottom(s)*.39*Math.Sqrt(age)*(1-.13*(i%3));
                    P(s,x+(int)(Math.Cos(a)*r*2),y+(int)(Math.Sin(a)*r+age*age*6),
                      age<.5 ? '*' : '.',i%4==0 ? ConsoleColor.White : Hue(b));
                }
            }
            int d=(int)(s.Width*(.34-.18*p));
            Butterfly(s,CX(s)-d,CY(s),t,.38+.14*p,level);
            Butterfly(s,CX(s)+d,CY(s),t+.25,.38+.14*p,level);
            T(s,CX(s)-1,CY(s),"<3",ConsoleColor.Red);
        }

        private static void End(Stage s,double t,double p)
        {
            for (int i=0;i<64;i++)
            {
                double a=i*2.4+t*.41,r=(1-p)*(2+i*.27);
                P(s,CX(s)+(int)(Math.Cos(a)*r*2),CY(s)+(int)(Math.Sin(a)*r),'.',Hue(i));
            }
            T(s,CX(s)-10,CY(s),"> world.search(you);",ConsoleColor.White);
            if ((int)(t*2)%2==0) P(s,CX(s)+10,CY(s),'_',ConsoleColor.Cyan);
        }
    }
}
