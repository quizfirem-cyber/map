import bpy, os, sys
S='/tmp/claude-0/s/804174399656/scratchpad'
def enable():
    import addon_utils
    m='bl_ext.user_default.mpfb'
    if not os.path.isdir(bpy.utils.user_resource('EXTENSIONS')+'/user_default/mpfb'):
        print(bpy.ops.extensions.package_install_files(filepath=S+'/dl/mpfb.zip', repo='user_default', enable_on_install=True))
    addon_utils.enable(m, default_set=True)
    from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
    return L
if __name__=='__main__':
    L=enable(); d=L.get_user_data(); print('DATA',d); os.makedirs(d,exist_ok=True)
    for k in os.listdir(S+'/dl/sys'):
        if not os.path.exists(d+'/'+k): os.symlink(S+'/dl/sys/'+k,d+'/'+k)
        elif not os.path.islink(d+'/'+k): import shutil; shutil.copytree(S+'/dl/sys/'+k,d+'/'+k,dirs_exist_ok=True)
    print(os.listdir(d))
