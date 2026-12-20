"""Recompute weighted editorial rankings and convert edit decisions to frame indices."""
from transcribe import save,stamp,Path,json
from track_faces import FPS
weights=dict(hook=20,clarity=20,emotion=15,arc=15,authenticity=10,visual=10,ending=5,replay=5)
# Scores are editorial judgements after review of the entire transcript. Ranges are search windows.
rows=[
('Ziarah ibu',1864,1938,[10,9,10,10,10,9,10,8],'Context, short visit, loss and prayer in his own words.',1),
('Siang atau malam',1480,1522,[10,10,9,9,10,9,8,9],'A precise question, sensory details and a qualification about the guards.',2),
('Dua minggu',804,844,[8,10,9,10,10,10,10,10],'A serious exchange pivots to a joke and the host responds.',3),
('Jasa Azizah',472,514,[8,10,9,10,10,9,10,8],'Concrete routine resolves in an acknowledgement of his wife.',4),
('Datang dan pergi',4204,4253,[10,10,8,9,9,9,9,8],'Transience of office leads to self-criticism and accountability.',5),
('Membaca untuk memimpin',425,467,[7,9,6,8,9,8,7,7],'Clear advice but the rest and health qualification comes later.',0),
('Foto dari London',595,638,[8,8,8,8,9,8,7,8],'The photograph has a good reveal. The speakers and locations need setup.',0),
('Bakal bapa mentua',651,692,[8,7,8,8,9,8,8,8],'Courtship story needs the preceding account of their meeting.',0),
('Masa bersama anak',897,937,[7,9,8,8,9,8,8,7],'A natural reflection, overlapping the stronger family segment.',0),
('Harga perubahan',1210,1252,[9,6,9,7,9,8,7,7],'A serious allegation would need more context than this excerpt allows.',0),
('Membaca dalam tahanan',1580,1620,[7,8,8,8,9,8,7,7],'Shifts from family to books and then to political organising.',0),
('Pulang dari Georgetown',1655,1700,[8,7,8,9,9,8,8,8],'A compelling decision with antecedents outside the window.',0),
('Anak kampung',1797,1837,[8,9,8,9,9,9,9,8],'Strong alternate with a full circle from international work to home.',0),
('Hancur dan pulih',1990,2028,[8,7,10,8,10,7,8,7],'Would duplicate the bereavement story and omit its circumstances.',0),
('Pasang surut',2171,2212,[8,8,8,9,9,8,9,9],'Memorable joke but less self-contained than the relationship exchange.',0),
('Susahnya berunding',2460,2501,[8,6,7,6,8,8,6,6],'Policy discussion continues well beyond this explanation.',0),
('Kopi dan mikrofon',3186,3226,[7,8,7,8,10,9,7,8],'A funny interruption amid two halves of an unfinished question.',0),
('Siapa yang putuskan?',3600,3640,[8,7,6,8,8,8,7,7],'Depends on the longer discussion of the inquiry and legal process.',0),
('Dengar, nilai, saring',4457,4496,[7,9,6,8,9,8,8,8],'Clear closing thought, with less narrative development.',0)]
# Trim points in source seconds, rounded once to the nearest native video frame. End exclusive.
edits=[[(1865.22,1867.96),(1898.71,1937.39)],[(1480.82,1521.79)],[(804.56,843.84)],[(472.14,513.23)],[(4204.16,4238.83),(4246.34,4252.37)]]
names=['Malam_Paling_Sedih','Tak_Tahu_Siang_Atau_Malam','Cinta_Dua_Minggu_Sekali','Pengorbanan_Wan_Azizah','Perdana_Menteri_Datang_Dan_Pergi']
meta=[
('Setengah jam bersama ibu','Anwar Ibrahim mengenang peluang menziarahi ibunya di hospital ketika beliau dipenjarakan.', 'Ibu Keluarga Kenangan','Open in custody, then go directly to the visit. Keep the pauses before the loss and let the last three acts of prayer stand alone.'),
('Siang atau malam?','Anwar mengimbau keadaan dalam lokap, bunyi azan yang sayup dan layanan polis yang menjaganya.', 'Pengalaman KisahHidup DalamTahanan','Retain the question, the 24-hour spotlight and the distinction he draws about the guards.'),
('Nasihat cinta yang buat Iskandar ketawa','Mula-mula tentang sabar dan restu keluarga. Sekali Anwar tunjuk ke arah Iskandar, terus pecah ketawa.', 'NasihatCinta RestuKeluarga IskandarRahman','Let the joke arrive in spoken order. Follow the pointing gesture and finish on genuine laughter.'),
('Bagi Anwar, yang berjasa itu Azizah','Di sebalik jadual yang padat, Anwar bercerita tentang peranan Wan Azizah dalam mendidik anak-anak mereka.', 'WanAzizah Keluarga AnakAnak','Keep the everyday details and allow the acknowledgement and his self-assessment to land without interruption.'),
('Perdana Menteri datang dan pergi','Anwar berkongsi harapannya untuk Malaysia dan bagaimana beliau menerima teguran.', 'Malaysia Kepimpinan Teguran','Move from temporary office to the danger of hatred and corruption. Omit the university example between criticism and improvement, keeping the same answer in order.')]
def run():
    source=json.load(open('analysis/full_transcript.json'))
    results=[]
    for subject,start,end,grades,why,num in rows:
        nearby=[s['text'] for s in source if s['start']<end+25 and s['end']>start-25]
        results.append(dict(topic=subject,window=[start,end],ratings=dict(zip(weights,grades)),score=round(sum(v*w for v,w in zip(grades,weights.values()))/10,2),decision=why,selected_as=num or None,context_asr=' '.join(nearby)))
    results.sort(key=lambda x:-x['score'])
    save('analysis/candidate_rankings.json',dict(weights_percent=weights,scale='0–10 per criterion. Editorial judgement only.',rankings=results))
    clips=[]
    for i,(name,segments,(title,desc,tags,concept)) in enumerate(zip(names,edits,meta),1):
        blocks=[];offset=0
        for l,r in segments:
            a,b=round(l*FPS),round(r*FPS)
            blocks.append(dict(start=a,stop=b,at=offset,source_in=stamp(a/FPS),source_out_exclusive=stamp(b/FPS)))
            offset+=b-a
        assert 38<=offset/FPS<=42
        clips.append(dict(number=i,stem=f'{i:02}_{name}',title=title,description=desc,hashtags=['#AnwarIbrahim','#SembangOhhYeahh']+['#'+t for t in tags.split()],source='https://www.youtube.com/live/mxgRNtWgDvM',channel='Anwar Ibrahim',segments=blocks,fps='30000/1001',frames=offset,duration_seconds=round(offset/FPS,6),concept=concept,rationale=rows[i-1][4]))
    save('analysis/selected_clips.json',clips)
    print([(r['topic'],r['score']) for r in results])
    print([(c['stem'],c['duration_seconds']) for c in clips])
if __name__=='__main__':run()
