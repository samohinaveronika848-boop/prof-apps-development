import hashlib,struct,zipfile,zlib,io
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
b=Path('AgroVista-Panorama.apk').read_bytes()
def n(x,p,sz=4):return int.from_bytes(x[p:p+sz],'little')
def parts(x):
 while x:
  k=n(x,0);assert 0<k<=len(x)-4;yield x[4:k+4];x=x[4+k:]
cd=n(b,len(b)-6);assert b[cd-16:cd]==b'APK Sig Block 42'
s=cd-n(b,cd-24,8)-8;assert n(b,s,8)==cd-s-8
assert n(b,s+16)==0x7109871a
signers,=parts(b[s+20:cd-24]);signer,=parts(signers)
data,sigs,pub=parts(signer)
sig,=parts(sigs);assert n(sig,0)==259
signature,=parts(sig[4:]);assert data[-4:]==bytes(4)
digests,certs=parts(data[:-4]);cert,=parts(certs)
key=x509.load_der_x509_certificate(cert).public_key()
assert key.public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)==pub
key.verify(signature,data,padding.PKCS1v15(),hashes.SHA256())
digest,=parts(digests);assert n(digest,0)==259
d,=parts(digest[4:]);h=hashlib.sha256
seq=[]
for part in (b[:s],b[cd:-22],b[-22:-6]+s.to_bytes(4,'little')+b[-2:]):
 for i in range(0,len(part),2**20):
  chunk=part[i:i+2**20];seq.append(h(struct.pack('<BI',165,len(chunk))+chunk).digest())
assert h(struct.pack('<BI',90,len(seq))+b''.join(seq)).digest()==d
z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip()==None
dex=z.read('classes.dex');assert len(dex)==n(dex,32) and hashlib.sha1(dex[32:]).digest()==dex[12:32] and zlib.adler32(dex[12:])==n(dex,8)
xml=z.read('AndroidManifest.xml');assert n(xml,4)==len(xml)
i=8;tags=[]
while i<len(xml):
 k=n(xml,i,2);size=n(xml,i+4);assert size>=8 and size%4==0
 if k==258:tags.append(n(xml,i+20))
 if k==259:assert tags.pop()==n(xml,i+20)
 i+=size
assert not tags and i==len(xml)
print('ZIP, v2 signature, signed content, DEX checksum, manifest chunks OK. No Android runtime test.')

info=z.getinfo('resources.arsc')
assert info.compress_type==0 and (info.header_offset+30+len(info.filename)+len(info.extra))%4==0
a=z.read('resources.arsc')
assert n(a,4)==len(a) and n(a,8)==1
p=12+n(a,16)
assert n(a,p,2)==0x200 and n(a,p+8)==127
i=p+n(a,p+2,2)
assert n(a,i,2)==1
for typ in [1,1,514]:assert n(a,i,2)==typ;i+=n(a,i+4)
assert n(a,i,2)==513 and i+n(a,i+4)==len(a)
assert n(a,i+16)+i==len(a)-16
assert bytes.fromhex('080000010000017f') in xml
assert 'res/drawable/launcher.png'.encode('utf-16le') in a
assert z.read('res/drawable/launcher.png')==z.read('assets/icon-192.png')
print('Icon reference, resource table, alignment, launcher PNG OK')
