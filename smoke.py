from speech import Dialogue
from bridge import explain,compose
from talk import describe
from language import LEXICON
from itertools import product
from random import Random
r=Random(22)
lines=['Waggamashami.','Thiel.','Ettu.','Nekū.','Mãt.','Lous.','Waggamashami ettu hoyoyin.','Asnakazé.','Lambu.','Mazkad.','Asnakazé mi sai sel?','Asnakazé se sai sel.','Asnakazé ti sai sel ne.','Senuy.','Nei.','Ne.','Mi{H02:L} ler nol{H02:R}.','Asnakazé melu.','Naye mi{H02:L} dun.','Ti{H02:L} ettu wal, sayi na{H02:L} mas?','Nekū mãt lous.','Ti{H02:L} wal, sayi na{H02:L} dun.','Nekū nekū.','Mi{H02:L} dun, tale shen{H02:L} rek.','Asnakazé asnakazé asnakazé asnakazé.', 'Ti{H02:L} nar kemu kora{H02:R}?','Ten dez shal.','Teluye mi{H02:L} dun.','Rak{H02:L} yal na{H02:R}?','Mi{H02:L}.','Asnakazé mey{H02:L}.']
ok=bad=0
for i in range(150):
 d=Dialogue()
 for j in range(20):
  l=r.choice(lines)
  try:a=d.turn(r.choice('AB'),l)
  except ValueError:bad+=1;continue
  except Exception:print(l,[z[1] for z in d.history]);raise
  try:assert explain(a,'A');describe(a)
  except Exception:print(l,a);raise
  ok+=1
print(ok,"accepted and",bad,"rejected in seeded mixed-context smoke test")
