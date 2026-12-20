exec(open('src/film.py').read())
q=surface(960,540);c=q.getCanvas();c.scale(.5,.5)
for func,t in [(hook,2.32),(hook,4.8),(prod,10.94),(architecture,20),(productivity,34),(work,46)]:
 func(t);q.makeImageSnapshot().save(f'previews/a{int(t)}.jpg',k.kJPEG,90)
