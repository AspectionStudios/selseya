"""Create a duration-controllable copy of the Kokoro model for the Selseya voice."""
import hashlib,sys,onnx
from onnx import helper as h,TensorProto as T
from pathlib import Path
base=Path(sys.argv[1] if len(sys.argv)>1 else 'tts/assets')
checks={'af_heart.bin':'d583ccff3cdca2f7fae535cb998ac07e9fcb90f09737b9a41fa2734ec44a8f0b','am_fenrir.bin':'c27989f741f7ee34d273a39d8a595cc0837d35f5ced9a29b7cc162614616df43','model_quantized.onnx':'fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478','tokenizer.json':'77a02c8e164413299b4b4c403b14f8e0e1c1b727db4d46a09d6327b861060a34'}
for file,digest in checks.items():
 if hashlib.sha256((base/file).read_bytes()).hexdigest()!=digest:raise ValueError('Unexpected file '+file)
net=onnx.load(base/'model_quantized.onnx')
g=net.graph
g.input.append(h.make_tensor_value_info('extra',T.FLOAT,[1,'sequence_length']))
i=next(i for i,n in enumerate(g.node) if n.output[0]=='/encoder/Clip_output_0')
g.node[i].output[0]='ordinary_frames'
g.node.insert(i+1,h.make_node('Add',['ordinary_frames','extra'],['/encoder/Clip_output_0'],name='SelseyaLength'))
g.output.append(h.make_tensor_value_info('/encoder/Clip_output_0',T.FLOAT,[1,'sequence_length']))
net.doc_string='Kokoro 82M v1.0 quantized ONNX, modified to control and expose per-token timing for Selseya.'
onnx.checker.check_model(net)
onnx.save(net,base/'selseya.onnx')
