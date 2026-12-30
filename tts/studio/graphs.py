import onnx,sys
from onnx import helper as h,TensorProto as T
from pathlib import Path
base=Path(sys.argv[1])
net=onnx.load(base/'selseya.onnx')
g=net.graph
name='/encoder/F0_proj/Conv_output_0'
idx=next(i for i,n in enumerate(g.node) if name in n.output)
g.node[idx].output[0]='base_pitch'
g.input.append(h.make_tensor_value_info('curve',T.FLOAT,[1,1,'ticks']))
g.node.insert(idx+1,h.make_node('Mul',['base_pitch','curve'],[name]))
onnx.checker.check_model(net)
onnx.save(net,base/'studio.onnx')
del g.input[-1]
del g.output[0]
needed={g.output[0].name}
for i in reversed(range(len(g.node))):
    n=g.node[i]
    if needed.intersection(n.output):needed.update(n.input)
    else:del g.node[i]
for i in reversed(range(len(g.initializer))):
    if g.initializer[i].name not in needed:del g.initializer[i]
onnx.checker.check_model(net)
onnx.save(net,base/'timer.onnx')
