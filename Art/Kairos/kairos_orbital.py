for side,x0,x1,upper,lower in [('R',564.5,590,(98.1,93.2,98.1),(100.4,104,101.1)),('L',608.5,634.8,(98.3,93.1,97.1),(101.3,104,99.8))]:
    def lidshape(t,v,top):
        # Join the canthi and frame the eye with actual upper/lower lid tissue.
        a=arc(t,upper);b=arc(t,lower)
        edge=(a+.19*(b-a) if top else b-.13*(b-a))
        outer=(a-4 if top else b+2.8)
        blend=sin(pi*t)**.75
        y=edge*(1-v)+outer*v
        return facept(x0+t*(x1-x0),y,(.00112*(1-v)+.00048*sin(pi*v))*blend-.0010*v*v-.0002*(1-blend))
    for top in (False,True):
        shell=patch('Upper orbital fold.'+side if top else 'Lower orbital fold.'+side,lambda t,v:lidshape(t,v,top),skin,44,7)
        if top:
            shell.data.materials.append(ink)
            for f in shell.data.polygons:
                if f.index<44 and 2<f.index<41:f.material_index=1

