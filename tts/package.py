from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,shutil
where=Path(sys.argv[1])
root=Path(__file__).resolve().parent
with ZipFile(where/'Selseya-Speak.zip','w',ZIP_DEFLATED,compresslevel=5) as z:
 for p in sorted((root/'offline').iterdir()):z.write(p,'Selseya-Speak/'+p.name)
 z.write(root/'README.md','Selseya-Speak/Read me.txt')
for k in ('am_fenrir','af_heart'):shutil.copyfile(root/(k+'.wav'),where/('Selseya-'+k+'.wav'))
with ZipFile(where/'Selseya-Speak.zip') as z:assert z.testzip() is None
