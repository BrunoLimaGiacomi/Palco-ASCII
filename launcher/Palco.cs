using System;
using System.IO;
using System.IO.Compression;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;
using System.Linq;
using System.Diagnostics;
using System.Collections.Generic;
using System.Reflection;
using System.Text;

internal sealed class Track {
    public readonly string Name, Key, Time;
    public Track(string line) {
        var p=line.Split('\t'); Name=p[0]; Key=p[1]; Time=p[2];
    }
    public string Edition(bool py) { return Name+"/"+(py?"Python":"C#"); }
    public string Player(bool py) {
        if (py) return (Key=="exec"?"WorldExecute":Key=="search"?"WorldSearch":Name)+".exe";
        if (Key=="exec") return @"Execute.SingAlone(Me)\bin\Release\Execute.SingAlone(Me).exe";
        if (Key=="search") return @"bin\WorldSearch.exe";
        return Key=="show"?@"console\Player.exe":@"console\Quartet.exe";
    }
    public string Music(bool py) {
        if(Key=="exec")return (py?"":@"Execute.SingAlone(Me)\bin\Release\")+"ghost.mp3";
        return Key=="search"?"worldsearch.mp3":Name+".mp3";
    }
    public string Args(bool py,bool silent) {
        string prefix=py||Key=="show"||Key=="exec"||Key=="search"?"":Key+" ";
        return prefix+(silent?"--preview ":"")+"--from 0";
    }
    public override string ToString(){return Name;}
}
internal static class Library {
    public static readonly string Local=AppDomain.CurrentDomain.BaseDirectory;
    static readonly Assembly App=Assembly.GetExecutingAssembly();
    public static readonly string Cache=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"PalcoASCII",App.ManifestModule.ModuleVersionId.ToString("N"));
    public static readonly Track[] Tracks=ReadCatalog();
    static Track[] ReadCatalog(){
        using(var f=new StreamReader(App.GetManifestResourceStream("Catalog"),Encoding.UTF8)){
            return f.ReadToEnd().Split(new[]{'\r','\n'},StringSplitOptions.RemoveEmptyEntries).Select(s=>new Track(s)).ToArray();
        }
    }
    public static string DirectoryFor(Track song,bool py,bool portable=false) {
        string name=song.Edition(py).Replace('/','\\');
        string path=Path.Combine(Local,name);
        return !portable&&File.Exists(Path.Combine(path,song.Player(py)))?path:Path.Combine(Cache,name);
    }
    static ZipArchive Assets(){
        var stream=App.GetManifestResourceStream("Bundle");
        if(stream==null)throw new FileNotFoundException("Compile os players da faixa ou use o executável completo da release.");
        return new ZipArchive(stream,ZipArchiveMode.Read);
    }
    public static MemoryStream Preview(Track song,bool py,bool portable=false){
        var path=Path.Combine(Local,song.Edition(py).Replace('/','\\'),song.Key=="exec"||song.Key=="search"?"preview.gif":"Previa.gif");
        if(!portable&&File.Exists(path))return new MemoryStream(File.ReadAllBytes(path));
        using(var zip=Assets()){
            var item=zip.GetEntry(song.Edition(py)+"/preview.gif");
            if(item==null)throw new InvalidDataException("Prévia ausente");
            var mem=new MemoryStream();
            using(var f=item.Open())f.CopyTo(mem);
            mem.Position=0;return mem;
        }
    }
    public static string Prepare(Track song,bool py,bool portable=false) {
        string dir=DirectoryFor(song,py,portable);
        string exe=Path.Combine(dir,song.Player(py));
        if(!dir.StartsWith(Cache+"\\",StringComparison.OrdinalIgnoreCase)) return exe;
        string prefix=song.Edition(py)+"/";
        using(var zip=Assets()){
            foreach(var item in zip.Entries){
                bool common=py&&song.Key=="show"&&item.FullName=="shared/Player.exe";
                if(!common&&(!item.FullName.StartsWith(prefix,StringComparison.Ordinal)||item.FullName.EndsWith(".gif")))continue;
                string rel=common?song.Player(py):item.FullName.Substring(prefix.Length);
                string target=Path.GetFullPath(Path.Combine(dir,rel));
                if(!target.StartsWith(dir+"\\",StringComparison.OrdinalIgnoreCase))throw new InvalidDataException();
                if(File.Exists(target)&&new FileInfo(target).Length==item.Length)continue;
                Directory.CreateDirectory(Path.GetDirectoryName(target));
                string tmp=target+"."+Guid.NewGuid().ToString("N");
                try{
                    item.ExtractToFile(tmp);
                    if(File.Exists(target))File.Replace(tmp,target,null);else File.Move(tmp,target);
                }finally{if(File.Exists(tmp))File.Delete(tmp);}
            }
        }
        if(!File.Exists(exe))throw new FileNotFoundException("Player não encontrado",exe);
        return exe;
    }
    public static string Audio(Track song,bool py){return Path.Combine(DirectoryFor(song,py),song.Music(py));}
    public static void AddAudio(Track song,string file){
        if(!File.Exists(file)||!String.Equals(Path.GetExtension(file),".mp3",StringComparison.OrdinalIgnoreCase))throw new InvalidDataException("Escolha um MP3.");
        foreach(bool py in new[]{false,true}){
            string path=Audio(song,py);
            if(File.Exists(path))continue;
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            File.Copy(file,path,false);
        }
    }
    public static Process Start(Track track,bool py,bool mute) {
        string path=Prepare(track,py);
        return Process.Start(new ProcessStartInfo(path,track.Args(py,mute)){
            WorkingDirectory=Path.GetDirectoryName(path),UseShellExecute=true
        });
    }
}
internal sealed class Palco : Form {
    static readonly Color bg=Color.FromArgb(11,14,22),card=Color.FromArgb(19,24,36),line=Color.FromArgb(40,48,68),mint=Color.FromArgb(87,231,193),white=Color.FromArgb(237,241,249),dim=Color.FromArgb(157,173,200);
    readonly ListBox list=new ListBox();
    readonly PictureBox preview=new PictureBox();
    readonly TextBox search=new TextBox();
    readonly Label title=new Label(),state=new Label(),badge=new Label(),count=new Label();
    readonly Button cs=new Button(),py=new Button(),play=new Button(),mp3=new Button(),silent=new Button();
    MemoryStream stream;
    Process playing;
    bool python;
    Track Selected {get{return list.SelectedItem as Track;}}
    static Font Face(float size,bool bold=false){return new Font("Segoe UI",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel);}
    static void At(Control c,int x,int y,int w,int h){c.SetBounds(x,y,w,h);}
    T Add<T>(T c,string text,float size,bool bold=false) where T:Control {
        c.BackColor=bg;c.ForeColor=white;c.Font=Face(size,bold);c.Text=text;
        var label=c as Label;
        if(label!=null){label.TextAlign=ContentAlignment.MiddleLeft;label.AutoEllipsis=true;}
        var button=c as Button;
        if(button!=null){button.FlatStyle=FlatStyle.Flat;button.FlatAppearance.BorderSize=0;button.Cursor=Cursors.Hand;}
        Controls.Add(c);return c;
    }
    protected override void OnPaint(PaintEventArgs e){
        base.OnPaint(e);
        int[] bars={10,22,34,17,27,11};
        using(var b=new SolidBrush(mint))
            for(int i=0;i<bars.Length;i++)e.Graphics.FillRectangle(b,25+i*6,36-bars[i]/2,4,bars[i]);
        using(var p=new Pen(line)){
            e.Graphics.DrawLine(p,0,73,Width,73);e.Graphics.DrawLine(p,321,73,321,Height);
        }
    }
    void LayoutStage(){
        int x=351,w=ClientSize.Width-x-30,h=ClientSize.Height;
        At(badge,x,91,w,24);At(title,x,116,w,55);
        At(cs,x,184,w/2-4,43);At(py,x+w/2+4,184,w-w/2-4,43);
        At(preview,x,242,w,h-365);At(state,x,h-116,w,31);
        At(play,x,h-77,w-(mp3.Visible?307:155),51);At(silent,x+w-(mp3.Visible?297:145),h-77,145,51);At(mp3,x+w-142,h-77,142,51);
        At(list,14,173,293,h-193);
    }
    public Palco(){
        Text="Palco ASCII";Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);BackColor=bg;ForeColor=white;DoubleBuffered=true;
        StartPosition=FormStartPosition.CenterScreen;KeyPreview=true;
        var area=Screen.PrimaryScreen.WorkingArea;
        MinimumSize=new Size(887,633);ClientSize=new Size(Math.Min(1160,area.Width-60),Math.Min(790,area.Height-80));
        At(Add(new Label(),"PALCO ASCII",22,true),73,12,215,45);
        var legend=Add(new Label(),"Espaço   Tocar       F3   Buscar       ←   C#       →   Python",14);
        legend.ForeColor=dim;legend.TextAlign=ContentAlignment.MiddleRight;
        At(legend,ClientSize.Width-496,15,461,40);legend.Anchor=AnchorStyles.Right|AnchorStyles.Top;
        Add(count,"",13,true).ForeColor=mint;At(count,25,86,250,30);
        Add(search,"",18).BackColor=card;search.BorderStyle=BorderStyle.FixedSingle;
        search.AccessibleName="Buscar música";At(search,24,124,273,34);
        Add(list,"",16);list.BorderStyle=BorderStyle.None;list.DrawMode=DrawMode.OwnerDrawFixed;
        list.ItemHeight=40;list.IntegralHeight=false;list.AccessibleName="Faixas";
        list.DrawItem+=DrawTrack;
        Add(badge,"",14,true).ForeColor=mint;Add(title,"",29,true);
        Add(cs,"C#   /   Terminal",16,true);Add(py,"Python   /   Pygame",16,true);
        Add(preview,"",12).BackColor=Color.FromArgb(6,8,14);preview.SizeMode=PictureBoxSizeMode.Zoom;
        Add(state,"",14).ForeColor=dim;Add(play,"▶    Tocar",17,true);
        Add(silent,"Sem som",15).BackColor=card;Add(mp3,"Adicionar MP3",15).BackColor=card;
        play.BackColor=mint;play.ForeColor=bg;
        search.TextChanged+=delegate{Filter();};
        list.SelectedIndexChanged+=delegate{ShowTrack();};
        list.DoubleClick+=delegate{Launch(false);};
        cs.Click+=delegate{python=false;ShowTrack();};
        py.Click+=delegate{python=true;ShowTrack();};
        play.Click+=delegate{Launch(false);};silent.Click+=delegate{Launch(true);};mp3.Click+=delegate{Import();};
        Resize+=delegate{LayoutStage();};LayoutStage();Filter();
        Shown+=delegate{list.Focus();};
    }
    void Filter(){
        var selected=Selected;
        list.BeginUpdate();list.Items.Clear();
        foreach(var song in Library.Tracks)if(song.Name.IndexOf(search.Text.Trim(),StringComparison.CurrentCultureIgnoreCase)>=0)list.Items.Add(song);
        list.SelectedIndex=list.Items.Count==0?-1:selected==null?0:Math.Max(0,list.Items.IndexOf(selected));list.EndUpdate();
        count.Text="BUSCAR   /   "+list.Items.Count+" FAIXAS";
        if(list.Items.Count==0)ShowTrack();
    }
    void DrawTrack(object sender,DrawItemEventArgs e){
        if(e.Index<0)return;
        var t=(Track)list.Items[e.Index];bool active=e.Index==list.SelectedIndex;
        var r=e.Bounds;
        using(var fill=new SolidBrush(active?Color.FromArgb(24,53,56):bg))e.Graphics.FillRectangle(fill,r);
        if(active)using(var b=new SolidBrush(mint))e.Graphics.FillRectangle(b,r.Left,r.Top,3,r.Height);
        var style=TextFormatFlags.Left|TextFormatFlags.VerticalCenter|TextFormatFlags.SingleLine|TextFormatFlags.NoPrefix|TextFormatFlags.EndEllipsis;
        TextRenderer.DrawText(e.Graphics,t.Name,list.Font,new Rectangle(9,r.Top,r.Width-64,r.Height),active?mint:white,style);
        TextRenderer.DrawText(e.Graphics,t.Time,count.Font,new Rectangle(r.Right-52,r.Top,52,r.Height),dim,style);
    }
    void ClearPreview(){
        var old=preview.Image;preview.Image=null;if(old!=null)old.Dispose();if(stream!=null)stream.Dispose();stream=null;
    }
    void ShowTrack(){
        var t=Selected;
        ClearPreview();
        cs.BackColor=python?card:mint;cs.ForeColor=python?dim:bg;
        py.BackColor=python?mint:card;py.ForeColor=python?bg:dim;
        play.Enabled=silent.Enabled=t!=null&&playing==null;
        title.Text=t==null?"Nenhuma faixa encontrada":t.Name;
        badge.Text=t==null?"":String.Format("FAIXA {0:00}    /    {1}    •    PRÉVIA",Array.IndexOf(Library.Tracks,t)+1,t.Time);
        state.Text="";
        mp3.Visible=t!=null&&(!File.Exists(Library.Audio(t,python))||!File.Exists(Library.Audio(t,!python)));
        int available=ClientSize.Width-381;
        At(play,351,ClientSize.Height-77,available-(mp3.Visible?307:155),51);
        At(silent,351+available-(mp3.Visible?297:145),ClientSize.Height-77,145,51);
        if(t==null)return;
        bool audio=File.Exists(Library.Audio(t,python));
        state.Text=playing!=null?"Reprodução em andamento":audio?"MP3 disponível    •    A prévia acima é silenciosa":"Adicione seu MP3 para tocar com áudio.";
        play.Text=audio?"▶    Tocar":"Selecionar MP3";
        try {stream=Library.Preview(t,python);preview.Image=Image.FromStream(stream);}
        catch(Exception err){state.Text=err.Message;}
    }
    bool Import(){
        if(Selected==null)return false;
        try{
            using(var picker=new OpenFileDialog{Filter="Música MP3|*.mp3",Title="Adicionar MP3 — "+Selected.Name}){
                if(picker.ShowDialog()!=DialogResult.OK)return false;
                Library.AddAudio(Selected,picker.FileName);ShowTrack();return true;
            }
        }catch(Exception ex){MessageBox.Show(ex.Message,Text);return false;}
    }
    void Launch(bool mute){
        if(Selected==null||playing!=null)return;
        if(!mute&&!File.Exists(Library.Audio(Selected,python))&&!Import())return;
        try{
            playing=Library.Start(Selected,python,mute);
            playing.SynchronizingObject=this;
            playing.Exited+=delegate{
                if(IsDisposed)return;
                int code=playing.ExitCode;playing.Dispose();playing=null;WindowState=FormWindowState.Normal;ShowTrack();Activate();
                if(code!=0)MessageBox.Show("O player encerrou com código "+code+". Verifique os arquivos da faixa.",Text);
            };
            play.Enabled=silent.Enabled=false;WindowState=FormWindowState.Minimized;
            playing.EnableRaisingEvents=true;
        }catch(Exception ex){playing=null;ShowTrack();MessageBox.Show(ex.Message,Text);}
    }
    protected override bool ProcessCmdKey(ref Message msg,Keys key){
        if(key==Keys.F3){search.Focus();search.SelectAll();return true;}
        if(key==Keys.Escape&&search.Text.Length>0){search.Clear();list.Focus();return true;}
        if(key==Keys.Enter){Launch(false);return true;}
        if(!search.Focused){
            if(key==Keys.Space){Launch(false);return true;}
            if(key==Keys.Left||key==Keys.Right){python=key==Keys.Right;ShowTrack();return true;}
        }
        return base.ProcessCmdKey(ref msg,key);
    }
    protected override void OnFormClosed(FormClosedEventArgs e){ClearPreview();base.OnFormClosed(e);}
    [STAThread] static int Main(string[] args){
        Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
        if(args.Length==1&&args[0]=="--check"){
            foreach(var song in Library.Tracks)foreach(var py in new[]{false,true}){
                using(var f=Library.Preview(song,py,true))using(var im=Image.FromStream(f)){if(im.Width<100)return 3;}
                if(!File.Exists(Library.Prepare(song,py,true)))return 4;
            }
            using(var form=new Palco()) { form.CreateControl(); }
            return Library.Tracks.Length==24?0:5;
        }
        Application.Run(new Palco());return 0;
    }
}
