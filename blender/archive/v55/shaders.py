from ctypes import *
from pathlib import Path
import re,os
os.environ['EGL_PLATFORM']='surfaceless'
e=CDLL('libEGL.so.1')
gl=CDLL('libGLESv2.so.2')
e.eglGetDisplay.restype=c_void_p
d=c_void_p(e.eglGetDisplay(0));assert e.eglInitialize(d,None,None)
assert e.eglBindAPI(0x30A0)
e.eglCreateContext.restype=c_void_p
ctx=c_void_p(e.eglCreateContext(d,None,None,(c_int*3)(0x3098,3,0x3038)))
assert ctx and e.eglMakeCurrent(d,None,None,ctx)
shaders=dict(re.findall(r'const (\w+)=`([^`]+)`',Path('w55/dist/gpu.js').read_text()))
for pair in ['surface','ink']:
 prog=gl.glCreateProgram()
 for suffix,kind in [('VS',0x8B31),('FS',0x8B30)]:
  sh=gl.glCreateShader(kind);source=c_char_p(shaders[pair+suffix].encode())
  gl.glShaderSource(sh,1,byref(source),None);gl.glCompileShader(sh)
  stat=c_int();gl.glGetShaderiv(sh,0x8B81,byref(stat));log=create_string_buffer(4096)
  gl.glGetShaderInfoLog(sh,4096,None,log);print(pair+suffix,stat.value,log.value)
  assert stat.value
  gl.glAttachShader(prog,sh)
 gl.glLinkProgram(prog);gl.glGetProgramiv(prog,0x8B82,byref(stat));assert stat.value
 print(pair,'linked')
