using System;
using System.IO;
using System.Collections.Generic;
using C=System.ConsoleColor;
namespace WorldSearch
{
    internal sealed class Story
    {
        // Coordinates are in a 96 x 24 theatre, silhouettes are drawn at native cell size.
        static readonly Dictionary<string,string[][]> atlas=new Dictionary<string,string[][]>();
        internal static void Load(string folder)
        {
            foreach(string block in File.ReadAllText(Path.Combine(folder,"art.txt")).Replace("\r","").TrimEnd().Split('@'))
            {
                if(block.Trim().Length==0) continue;
                int n=block.IndexOf('\n');
                string[] poses=block.Substring(n+1).TrimEnd().Split(new[]{"\n%\n"},StringSplitOptions.None);
                atlas[block.Substring(0,n)]=Array.ConvertAll(poses,a=>a.Split('\n'));
            }
        }
        readonly Stage s;
        readonly int w,h;
        readonly double t,p,v;
        readonly string place,weather,action;
        readonly string[] actors;
        static readonly C[] colors={C.Cyan,C.Yellow,C.Magenta,C.Green,C.Red,C.White,C.Blue};
        readonly C main,hot,low;
        const C D=C.DarkGray,W=C.White;
        internal Story(Stage canvas, double time,double progress,double level,string key)
        {
            s=canvas;w=s.Width;h=s.Height-5;t=time;p=progress;v=level;
            var a=key.Split(' ');
            place=a[0];weather=a[1];action=a[2]; actors=new[]{a[3],a[4],a[5]};
            main=colors[a[6][0]-'0'];hot=colors[a[6][1]-'0'];low=(C)((int)main-8);
        }
        static int R(double x){return (int)Math.Round(x);}
        static double E(double q){q=Math.Max(0,Math.Min(1,q));return q*q*(3-2*q);}
        void Put(int a,int b,char glyph,C c){if(a>0&&a<w-1&&b>0&&b<=h)s.Put(a,b,glyph,c);}
        void Row(int a,int b,string str,C c){for(int i=0;i<str.Length;i++)Put(a+i-str.Length/2,b,str[i],c);}
        void Back()
        {
            int baseY=R(h*.82);
            if(place=="hall"||place=="glass"||place=="clock")
            {
                for(int side=-1;side<=1;side+=2)
                {
                    int a=w/2+side*(w/2-6);
                    for(int j=3;j<h-1;j++)Row(a,j,"| : |",D);
                    Row(a,1,"[=======]",low);Row(a,2,@" \_____/",low);Row(a,h-1,@"/_______\",low);
                    for(int j=0;j<w/3;j++)Put(a-side*j,Math.Max(1,h/3-R(Math.Sqrt(j*3))),'.',low);
                }
            }
            if(place=="clock")
            {
                for(int i=0;i<60;i++)
                {
                    double a=i*Math.PI/30;
                    Put(w/2+R(h*.94*Math.Sin(a)),h/2+1-R(h*.45*Math.Cos(a)),i%5==0?'|':'.',i%5==0?hot:D);
                }
            }
            if(place=="woods"||place=="snow"||place=="field")
            {
                for(int i=0;i<6;i++)
                {
                    int x=i<3?3+i*7:w-4-(i-3)*7;
                    int z=baseY-2*i%3;int size=Math.Max(4,R((.67-.15*(i%3))*h));
                    for(int j=0;j<size;j++)
                    {
                        int r=j/3+1;
                        Put(x-r,z-size+j,'/',low);Put(x+r,z-size+j,'\\',low);
                        if(j%4==3)Row(x,z-size+j,new string('_',2*r-1),D);
                    }
                    Row(x,z,"||",D);
                }
            }
            if(place=="city"||place=="ruins")
            {
                for(int i=1;i<w;i+=7)
                {
                    int z=baseY-2-(i*339%17)*h/42;
                    Row(i,z,".----.",D);
                    for(int j=z+1;j<=baseY;j++)
                        Row(i,j,j%3==0?"| [] |":"|    |",j%3==0?low:D);
                }
            }
            if(place=="sea"||place=="lake"||place=="sky"||place=="peaks"||place=="ice")
            {
                for(int i=0;i<w;i++)
                {
                    int z=baseY-R(h*.25*Math.Abs(Math.Sin(.085*i+1)+.19*Math.Sin(.4*i)));
                    Put(i,z,i%3==0?'/':'.',D);
                }
            }
            for(int i=0;i<w;i++)
            {
                if(place=="sea"||place=="lake")
                {
                    for(int j=baseY;j<=h;j+=2)
                        if(Math.Sin(i*.31+j+t*2)>.3)Put(i,j,j==baseY?'~':'-',j==baseY?low:D);
                }
                else if(place!="sky"&&place!="void"&&place!="clock"&&place!="glass")
                    Put(i,baseY+1,i%6==0?'.':'_',D);
            }
            for(int j=0;j<w*h/58;j++)
            {
                bool rain=weather=="rain", up=weather=="fire"||weather=="glow", stars=weather=="stars";
                int x=1+(int)((j*73+j*j*13+(stars?0:t*(rain?4:1+j%3)))%(w-2));
                int y=1+(int)((j*37+j*j*7+(stars?0:t*(rain?14:1+j%4)))%h);
                if(up)y=h-y+1;
                bool lit=Math.Sin(t*2+j)>.91-.21*v;
                Put(x,y,rain?'/':weather=="petal"?'\'':lit?'*':'.',lit?hot:low);
            }
        }
        void Sprite(string name,double cx,double cy,C ink,double fade,bool flip)
        {
            if(name=="-"||fade>=1)return;
            switch(name)
            {
                case "bird":case "bug":case "feather":case "drake":case "wing":
                    cy+=1.3*Math.Sin(t*2.15);cx+=1.7*Math.Cos(t*1.73);break;
                case "ship":case "boat":case "carrier":cy=16.6+.75*Math.Sin(t*1.75);break;
                case "tower":case "throne":case "tomb":case "gate":case "well":case "home":
                case "stone":case "spire":case "bars":case "chest":cy=14.6;break;
                case "hammer":case "axe":case "fist":case "sword":case "brush":case "pen":
                    cy-=1.55*Math.Pow(Math.Max(0,Math.Sin(t*4.3)),3);break;
                case "jet":case "rival":case "delta":case "formation":
                    cy+=.82*Math.Sin(t*2.4);cx+=1.36*Math.Cos(t*2);break;
            }
            var all=atlas[name];var rows=all[(int)(t*3.7)%all.Length];
            int width=0;foreach(var line in rows)width=Math.Max(width,line.Length);
            int cols=Math.Min(width,w/(actors[2]=="-"?2:3)-1), height=Math.Min(rows.Length,h-1);
            int a=Math.Max(1,Math.Min(w-cols-1,R(cx*w/96)-cols/2));
            int b=Math.Max(1,Math.Min(h-height+1,R(cy*h/24)-height/2));
            if(fade<.18)
            {
                switch(name)
                {
                    case "jet":case "rival":
                        int edge=flip?a+cols:a-1;
                        for(int k=0;k<3+v*9;k++)Put(edge+(flip?k:-k),b+height/2,k<3?'=':'-',k<3?W:hot);
                        break;
                    case "singer":case "bell":case "radio":case "drum":case "harp":case "choir":case "bug":
                        int gap=1+R((t*4)%4);
                        Row(a-gap-1,b+height/2,"((",hot);
                        Row(a+cols+gap,b+height/2,"))",hot);
                        break;
                }
            }
            for(int j=0;j<height;j++)
            {
                var line=rows[R(j*(rows.Length-1.0)/Math.Max(1,height-1))];
                for(int i=0;i<cols;i++)
                {
                    int u=R((flip?cols-i-1:i)*(width-1.0)/Math.Max(1,cols-1));
                    char c=u<line.Length?line[u]:' ';
                    if(flip){const string l="/\\()<>[]{}",r="\\/)(><][}{";int k=l.IndexOf(c);if(k>=0)c=r[k];}
                    double q=fade*1.5-((j*31+i*17)%97)*.01;
                    if(q>.5||c==' '&&fade>0)continue;
                    C hue="*+o".IndexOf(c)>=0?hot:"._'".IndexOf(c)>=0?W:ink;
                    if(q>0){Put(a+i+R(q*(i-cols/2)),b+j-R(q*13),q>.24?'.':'*',hue);continue;}
                    Put(a+i,b+j,c,hue);
                }
            }
            if(fade<.1 && (name=="watch"||name=="radar"))
            {
                double theta=t*(name=="radar"?1.7:.72);
                for(int k=1;k<=3;k++)Put(a+cols/2+R(k*Math.Sin(theta)),b+height/2+(name=="watch"?1:0)-R(k*.75*Math.Cos(theta)),'*',hot);
            }
            if(fade<.1 && (name=="book"||name=="page"||name=="canvas"||name=="type"))
                for(int k=0;k<(int)(t*5)%Math.Max(1,cols/2);k++)Put(a+cols/4+k,b+height/3,'=',hot);
        }
        internal void Draw()
        {
            Back();
            double a=E(p*3),b=E(3*p-1),c=E(3*p-2);
            double x=18+6*a,y=14,u=78-6*a,z=13,m=48,n=10,fa=0,fb=0,fc=1-a;
            bool flip=false;
            switch(action)
            {
                case "meet":x+=11*b;u-=11*b;n-=5*c;break;
                case "break":case "burn":fb=c;fc=1-b;m=28+40*b;n=12;break;
                case "duel":x+=12*b-10*c;u-=12*b-12*c;fc=1-b;n=11;flip=true;break;
                case "chase":x=11+39*p;u=43+41*p;m=75-60*p;n=5;break;
                case "rise":case "grow":n=19-12*(.5*a+.5*b);z-=4*c;break;
                case "give":m=x+11+(u-x-22)*(.5*a+.5*b);n=12-4*Math.Sin(b*Math.PI);fc=c;break;
                case "flight":x=10+54*p;y=15-9*a+3*c;u=35+50*p;z=17-4*b;n=19;fc=Math.Max(fc,.95*b);break;
                case "sink":case "fall":n=5+13*b;fc=1-a+c;break;
                case "cross":
                    double spread=Math.Pow(Math.Sin(p*Math.PI),3);
                    x=15+64*p;u=81-64*p;y=13+5*spread;z=13-6*spread;n=6;
                    fc=Math.Max(fc,spread);flip=true;break;
                case "open":x-=10*b;u+=10*b;fc=1-b;break;
                case "free":fa=c;n=16-10*b;m=37+37*c;break;
                case "orbit":double angle=p*6.28;x=48-28*Math.Cos(angle);u=96-x;y=12+7*Math.Sin(angle);z=24-y;fc=Math.Max(fc,Math.Pow(Math.Abs(Math.Sin(angle)),5));break;
                case "guard":x=23+10*b;u=76-10*b;m=48;n=6+3*c;break;
                case "call":m=32+32*b;n=8+2*Math.Sin(t*2);fc=1-a+c;break;
            }
            if(action=="duel"||action=="break"||action=="burn"||action=="give"||action=="call")
                for(int i=0;i<15;i++)
                {
                    double f=(t*.65+i/15.0)%1;
                    Put(R((x+(u-x)*f)*w/96),R((y+(z-y)*f-3*Math.Sin(f*Math.PI))*h/24),i%4==0?'*':'.',hot);
                }
            Sprite(actors[2],m,n+.6*Math.Sin(t*2),W,fc,false);
            Sprite(actors[1],u,z+.6*Math.Cos(t*1.5),hot,fb,flip);
            Sprite(actors[0],x,y+.6*Math.Sin(t*1.7),main,fa,false);
        }
    }
}
