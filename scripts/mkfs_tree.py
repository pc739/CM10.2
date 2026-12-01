import os,re,sys
root=sys.argv[1]; script=sys.argv[2]
src=open(script,encoding='utf-8',errors='ignore').read()
src=re.sub(r';\s*\n\s*',';\n',src)
links=perms=0
for st in re.split(r';',src):
    st=st.strip()
    if st.startswith('symlink(') and st.endswith(')'):
        inner=st[len('symlink('):-1]
        args=re.findall(r'"([^"]*)"',inner)
        if not args: continue
        target=args[0]
        for p in args[1:]:
            rel=p.lstrip('/')
            if not rel.startswith('system/'): continue
            path=os.path.join(root,rel[7:])
            os.makedirs(os.path.dirname(path),exist_ok=True)
            if os.path.lexists(path): os.remove(path)
            os.symlink(target,path); links+=1
        continue
    m=re.match(r'set_perm_recursive\((\d+),\s*(\d+),\s*(0?\d+),\s*(0?\d+),\s*"([^"]*)"\)$',st)
    if m:
        uid,gid,dm,fm,p=m.groups(); dm=int(dm,8); fm=int(fm,8)
        rel=p.lstrip('/')
        if not (rel.startswith('system/') or rel=='system'): continue
        base=os.path.join(root, rel[7:] if rel!='system' else '')
        if not os.path.isdir(base): continue
        for dp,dns,fns in os.walk(base):
            os.chown(dp,int(uid),int(gid)); os.chmod(dp,dm)
            for f in fns:
                fp=os.path.join(dp,f)
                if os.path.islink(fp): continue
                os.chown(fp,int(uid),int(gid)); os.chmod(fp,fm)
        perms+=1; continue
    m=re.match(r'set_perm\((\d+),\s*(\d+),\s*(0?\d+),\s*"([^"]*)"\)$',st)
    if m:
        uid,gid,mode,p=m.groups()
        rel=p.lstrip('/')
        if not (rel.startswith('system/') or rel=='system'): continue
        fp=os.path.join(root, rel[7:] if rel!='system' else '')
        if os.path.exists(fp) and not os.path.islink(fp):
            os.chown(fp,int(uid),int(gid)); os.chmod(fp,int(mode,8)); perms+=1
print('links',links,'perms',perms)
