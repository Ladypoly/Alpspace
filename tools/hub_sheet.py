# Contact sheet of images: blender -b --python hub_sheet.py -- out.png cols cell img...
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; out,cols,cell=a[0],int(a[1]),int(a[2]); fs=a[3:]
ch=int(cell*float(__import__('os').environ.get('AR','1'))); rows=(len(fs)+cols-1)//cols; S=np.zeros((rows*ch,cols*cell,4),np.float32); S[...,3]=1
for i,f in enumerate(fs):
    im=bpy.data.images.load(f); w,h=im.size
    s=min(cell/w,ch/h); im.scale(max(1,int(w*s)),max(1,int(h*s))); w,h=im.size
    p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); p=p.reshape(h,w,4)
    r,c=divmod(i,cols); y=(rows-1-r)*ch; S[y:y+h,c*cell:c*cell+w]=p; S[y:y+h,c*cell:c*cell+w,3]=1
o=bpy.data.images.new('o',cols*cell,rows*ch); o.pixels.foreach_set(S.ravel()); o.filepath_raw=out; o.file_format='PNG'; o.save()
