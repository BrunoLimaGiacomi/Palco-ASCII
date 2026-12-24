"""Package a complete Windows player. Only allowlisted runtime files go into the executable."""
from pathlib import Path
import argparse
import csv
import logging
import os
import subprocess
import struct
import zipfile

HERE=Path(__file__).resolve().parent

def icon(path:Path)->None:
    pixels=bytearray()
    heights=(14,26,38,24,30,12)
    for y in range(64):
        for x in range(64):
            alpha=255 if max(0,abs(x-32)-18)**2+max(0,abs(y-32)-18)**2 < 185 else 0
            lit=any(abs(x-(12+8*k))<=2 and abs(y-32)<h//2 for k,h in enumerate(heights))
            pixels.extend((193,231,87,255) if lit else (23,15,11,alpha))
    data=struct.pack('<IiiHHIIiiII',40,64,128,1,32,0,len(pixels),0,0,0,0)+pixels+bytes(512)
    path.write_bytes(struct.pack('<HHHBBBBHHII',0,1,1,64,64,0,0,1,32,len(data),22)+data)

def package(root:Path,dest:Path)->None:
    dest.mkdir(parents=True,exist_ok=True)
    bundle=dest/'library.zip'
    shared=None
    icon(dest/'Palco.ico')
    with (HERE/'catalog.tsv').open(encoding='utf8') as src,zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as zipout:
        for name,key,_ in csv.reader(src,delimiter='\t'):
            for edition in ('C#','Python'):
                d=root/name/edition
                prefix=name+'/'+edition+'/'
                gif='preview.gif' if key in ('exec','search') else 'Previa.gif'
                zipout.write(d/gif,prefix+'preview.gif')
                if edition=='Python':
                    player={'exec':'WorldExecute','search':'WorldSearch'}.get(key,name)+'.exe'
                    if key=='show':
                        if shared is None:
                            shared=d/player
                            zipout.write(shared,'shared/Player.exe')
                        files=[d/n for n in ('art.txt','pulse.bin','score.tsv','track.txt')]
                    else:files=[d/player]
                elif key=='exec':
                    b=d/'Execute.SingAlone(Me)'/'bin'/'Release'
                    files=[b/'Execute.SingAlone(Me).exe',*b.glob('*.dll'),*b.glob('*.exe.config'),*(b/'textFiles').glob('*.txt')]
                elif key=='search':
                    files=[d/'bin'/n for n in ('WorldSearch.exe','NAudio.dll','score.tsv')]
                else:
                    files=[f for f in (d/'console').iterdir() if f.name in ('NAudio.dll','Player.exe','Quartet.exe','stage.bin','track.txt','art.txt') or f.suffix=='.tsv']
                for f in files:
                    zipout.write(f,prefix+f.relative_to(d).as_posix())
    framework=Path(os.environ['WINDIR'])/'Microsoft.NET'/'Framework64'/'v4.0.30319'
    if not framework.exists():framework=framework.parents[1]/'Framework'/'v4.0.30319'
    command=[str(framework/'csc.exe'),'/nologo','/optimize+','/codepage:65001','/target:winexe',
             '/r:System.IO.Compression.dll','/r:System.IO.Compression.FileSystem.dll','/r:System.Windows.Forms.dll',
             '/r:System.Drawing.dll','/win32icon:'+str(dest/'Palco.ico'),'/resource:'+str(HERE/'catalog.tsv')+',Catalog',
             '/resource:'+str(bundle)+',Bundle','/out:'+str(dest/'Palco ASCII.exe'),str(HERE/'Palco.cs')]
    subprocess.run(command,check=True)
    logging.info('Built %s',dest/'Palco ASCII.exe')

if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parent)
    parser.add_argument('--out',type=Path,default=HERE.parent/'dist')
    args=parser.parse_args()
    package(args.root.resolve(),args.out.resolve())

