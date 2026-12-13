"""Relocate Blender's moov atom, fix chunk offsets and verify AVC timing."""
import struct,sys
from pathlib import Path
P=Path(__file__).resolve().parent.parent/'Revision'
def u(b,i):return int.from_bytes(b[i:i+4],'big')
def atoms(b,i,e):
 while i<e:
  size=u(b,i)
  if size==1:size=int.from_bytes(b[i+8:i+16],'big')
  assert 8<=size<=e-i
  yield b[i+4:i+8],i,size
  i+=size
def finish(path):
 d=path.read_bytes()
 boxes={a:(i,n) for a,i,n in atoms(d,0,len(d))}
 m,n=boxes[b'moov'];pos=boxes[b'mdat'][0];moov=bytearray(d[m:m+n])
 def correct(i,e):
  for a,o,z in atoms(moov,i,e):
   if a in (b'trak',b'mdia',b'minf',b'stbl'):correct(o+8,o+z)
   if a in (b'stco',b'co64'):
    w=4 if a==b'stco' else 8
    for p in range(o+16,o+z,w):
     loc=int.from_bytes(moov[p:p+w],'big');assert pos<loc<m
     moov[p:p+w]=(loc+n).to_bytes(w,'big')
 if m>pos:
  correct(8,n);d=d[:pos]+moov+d[pos:m]+d[m+n:]
 t=d.index(b'mdhd')+4;sec=u(d,t+16)/u(d,t+12);frames=u(d,d.index(b'stsz')+12)
 w,h=struct.unpack_from('>II',d,d.index(b'tkhd')+80)
 i=d.index(b'avcC')+4;avc=d[i:i+64]
 assert d.index(b'moov')<d.index(b'mdat') and sec==6 and frames==360 and b'soun' not in moov and b'avc1' in moov
 # Read chroma_format_idc from the first high-profile SPS.
 assert avc[1]==100 and avc[8]&31==7
 bits=''.join(format(x,'08b') for x in avc[12:])
 def ue():
  nonlocal bits
  n=bits.index('1');k=int(bits[n:n+n+1],2)-1;bits=bits[2*n+1:];return k
 ue();assert ue()==1 and ue()==0 and ue()==0
 if m>pos:
  tmp=path.with_suffix('.fast');tmp.write_bytes(d);tmp.replace(path)
 print(path.name,w>>16,h>>16,frames,sec,'AVC 420 8bit silent faststart')
if __name__=='__main__':
 for tag in sys.argv[1:]:finish(P/('REALITY_FRACTURE_'+tag+'.mp4'))
