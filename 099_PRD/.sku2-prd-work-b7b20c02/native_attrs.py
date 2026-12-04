import ctypes, os, sys, runpy, struct
from ctypes import wintypes as w
K=ctypes.WinDLL('kernel32',use_last_error=True)
N=ctypes.WinDLL('ntdll',use_last_error=True)
K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,w.LPVOID,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE
K.CloseHandle.argtypes=[w.HANDLE]
class Io(ctypes.Structure):
    _fields_=[('result',ctypes.c_void_p),('count',ctypes.c_size_t)]
N.NtSetEaFile.argtypes=[w.HANDLE,ctypes.POINTER(Io),ctypes.c_void_p,w.ULONG]
N.NtSetEaFile.restype=w.LONG
N.NtQueryEaFile.argtypes=[w.HANDLE,ctypes.POINTER(Io),ctypes.c_void_p,w.ULONG,ctypes.c_ubyte,ctypes.c_void_p,w.ULONG,ctypes.c_void_p,ctypes.c_ubyte]
N.NtQueryEaFile.restype=w.LONG
def attr(file,name,value=None,**kw):
    key=os.fsdecode(name).encode('ascii')
    if key not in [b'user.library-file-version',b'user.library-file-id']:raise ValueError(key)
    handle=K.CreateFileW(os.fsdecode(file),0x08|(0x10 if value is not None else 0),7,None,3,0x80,None)
    if handle==w.HANDLE(-1).value:raise ctypes.WinError(ctypes.get_last_error())
    try:
        ios=Io()
        if value is not None:
            buff=struct.pack('<IBBH',0,0,len(key),len(value))+key+b'\0'+value
            status=N.NtSetEaFile(handle,ctypes.byref(ios),buff,len(buff))
        else:
            buff=struct.pack('<IB',0,len(key))+key+b'\0'
            out=ctypes.create_string_buffer(4096)
            status=N.NtQueryEaFile(handle,ctypes.byref(ios),out,len(out),True,buff,len(buff),None,True)
        if status<0:raise OSError('EA status 0x%08X'%(status&0xffffffff))
        if value is None:
            _,_,n,l=struct.unpack_from('<IBBH',out.raw);return out.raw[9+n:9+n+l]
    finally:K.CloseHandle(handle)
os.setxattr=lambda p,k,v,*a,**kw:attr(p,k,v)
os.getxattr=lambda p,k,*a,**kw:attr(p,k)
sys.argv=sys.argv[1:]
sys.path.insert(0,os.path.dirname(sys.argv[0]))
runpy.run_path(sys.argv[0],run_name='__main__')
