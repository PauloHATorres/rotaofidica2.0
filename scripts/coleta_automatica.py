# Rota Ofídica 2.0 — versão executável do notebook de coleta automática.

from pathlib import Path
from collections import Counter, defaultdict
import csv, json, hashlib, io, random, sqlite3, time, shutil, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timezone
from PIL import Image, ImageOps, ImageFilter, ImageStat

OUT = Path('/kaggle/working/rota_ofidica_2_v030')
OUT.mkdir(parents=True, exist_ok=True)
# Rodada inicial; não aumentar para descarga em massa pela API.
TARGETS = {'B':100,'C':100,'E':100,'L':100,'O':100,'N':100}
OBS_PER_TAXON = 400
API_PAGE_SIZES = (40, 20, 10, 5)
MAX_CANDIDATES = 1800
MAX_ATTEMPTS = 1500
SEED = 42
MAX_STORAGE = 18_000_000_000
# Limite provisório por espécie, exceto C/L devido à disponibilidade/restrição taxonômica.
SPECIES_CAP = {'B':25,'C':100,'E':25,'L':100,'O':25,'N':25}
TAXA = {'B':['Bothrops','Bothrocophias'], 'C':['Crotalus'], 'E':['Micrurus'], 'L':['Lachesis'],
        'O':['Serpentes'], 'N':['Teiidae','Anguidae','Amphisbaenidae','Gymnophiona','Anura','Anguilliformes']}
MEDICAL = {'Bothrops':'B','Bothrocophias':'B','Crotalus':'C','Micrurus':'E','Lachesis':'L'}
LICENSES = {'cc0','cc-by'}
API = 'https://api.inaturalist.org/v1'
S3 = 'https://inaturalist-open-data.s3.amazonaws.com'
BLOCK_SOURCE = 'BLOQUEIO_TREINAMENTO.csv, Google Drive, recuperado em 19/12/2026'

BLOCK_PAIRS = [['335366996', '609229019'], ['357338394', '651732062'], ['272670311', '490563463'], ['340816926', '620284158'], ['289231677', '520204859'], ['315923331', '570754027'], ['339487188', '617586317'], ['286594490', '515237019'], ['331751693', '601899100'], ['284808289', '511889326'], ['341019222', '620703680'], ['335293188', '609077746'], ['335896614', '610298138'], ['281505108', '505692588'], ['340810660', '620273724'], ['336786000', '612089753'], ['343177832', '625071994'], ['319242914', '577058095'], ['339929050', '618472642'], ['268532686', '482701943'], ['290253492', '522128086'], ['336682036', '611878129'], ['356485197', '650101437'], ['295225765', '531454340'], ['305887268', '551566002'], ['311230684', '561814520'], ['346257798', '631148599'], ['350267941', '639066593'], ['331527534', '601445545'], ['305887275', '551566024'], ['338629386', '615857909'], ['358370484', '653675228'], ['319356084', '577274824'], ['328099117', '594469422'], ['337545016', '613635044'], ['333075283', '604620259'], ['326689568', '591718305'], ['333581811', '605645872'], ['357214358', '651472611'], ['319356088', '577276212'], ['330295205', '598903180'], ['328520705', '595320582'], ['342717948', '624149633'], ['324653693', '587656380'], ['342242744', '623200780'], ['319356080', '577274620'], ['337810157', '614180828'], ['284460398', '511227328'], ['330046958', '598395641'], ['357214375', '651472849'], ['269710109', '484972455'], ['319356085', '577275691'], ['349209932', '636995784'], ['339929049', '618472658'], ['328236232', '594745869'], ['336448779', '611400772'], ['332371669', '603175865'], ['334681290', '607831489'], ['344227621', '627175388'], ['319356082', '577274684'], ['317104346', '572968466'], ['357919603', '652866236'], ['267423705', '480580494'], ['287034853', '516080582'], ['347667133', '633939837'], ['292165462', '525734841'], ['347594027', '633797877'], ['269710110', '484972589'], ['336308338', '611116528'], ['270189827', '485884497'], ['338716841', '616034420'], ['343014700', '624738609'], ['341111181', '620901837'], ['270711952', '486878517'], ['357919602', '652863197'], ['337826309', '614205306'], ['357709559', '652459432'], ['330486700', '599295146'], ['317104352', '572968478'], ['283225378', '508893845'], ['282852636', '508211650'], ['325980009', '607808179'], ['327754009', '593819969'], ['360646715', '658071125'], ['347313392', '633240212'], ['321773642', '581972562'], ['345681893', '630015288'], ['345156450', '629989711'], ['338198827', '614977486'], ['353063035', '644257081'], ['203103409', '358792949'], ['200209561', '353195915'], ['198993423', '350838451'], ['269710101', '484971765'], ['235441943', '418715540'], ['208716855', '369310950'], ['279602002', '502091862'], ['260602861', '468031651'], ['268825102', '483258110'], ['251797118', '450603891'], ['260602865', '468031200'], ['212684834', '375833542'], ['265481692', '476868060'], ['254162246', '455191144'], ['260602862', '468030340'], ['267255650', '480259000'], ['204401627', '361290284'], ['260602875', '468033472'], ['268825106', '483259151'], ['208462972', '368843262'], ['269710099', '484971153'], ['260441628', '467709336'], ['319552985', '577650569'], ['259525892', '465891209'], ['254895527', '456672962'], ['269710098', '484971293'], ['261753492', '470315363'], ['291998612', '525421145'], ['203597072', '359742190'], ['319552987', '577650597'], ['268825107', '483259352'], ['260602870', '468032459'], ['200150944', '353074612'], ['201074564', '354880410'], ['254242069', '455350743'], ['269710094', '484970771'], ['199519728', '351868534'], ['196690339', '346229500'], ['257466664', '461869680'], ['262344606', '471305955'], ['269670699', '484878398'], ['268825103', '483258257'], ['264515007', '474978122'], ['251892503', '450804471'], ['255937462', '458760132'], ['251932654', '450881055'], ['261641353', '470091314'], ['209072014', '369969364'], ['248492998', '444014742'], ['243888129', '434955254'], ['263111520', '472605089'], ['258200841', '463223830'], ['260602877', '468034120'], ['255233732', '457356884'], ['225808916', '400396033'], ['208702023', '369286296'], ['266455033', '478742479'], ['357338387', '651731768'], ['269710095', '484971044'], ['239172583', '425951379'], ['202465462', '357577799'], ['44310873', '70249515'], ['249794377', '446604128'], ['238324496', '424278853'], ['205932530', '364179404'], ['64458467', '103634717'], ['221753104', '392737556'], ['204783291', '362003759'], ['134850757', '229925704'], ['216672553', '383649959'], ['338329643', '615247243'], ['267965933', '481614798'], ['259458919', '465758983'], ['358372190', '653740227'], ['205940325', '364193725'], ['213365147', '377076848'], ['341674518', '622052970'], ['112649808', '190289771'], ['198606479', '350082860'], ['141017462', '241481608'], ['225396677', '399614627'], ['238324191', '424278394'], ['265526108', '515202155'], ['104640314', '175381221'], ['263111521', '472605421'], ['268270755', '482195278'], ['214242725', '378639574'], ['202764687', '358141535'], ['201491897', '355692132'], ['163343212', '282505331'], ['104422516', '174967164'], ['41903096', '66496157'], ['64760330', '104171073'], ['200509590', '353780206'], ['149238155', '257131838'], ['225765131', '400300984'], ['40056383', '63615895'], ['346481435', '631588196'], ['304342268', '548636113'], ['220353147', '390122006'], ['340249782', '619147843'], ['73789531', '120517371'], ['84559696', '138993411'], ['192558705', '338060759'], ['106995178', '179883198'], ['184945615', '322908688'], ['42126216', '66855220'], ['59252920', '94668364'], ['207829067', '367660483'], ['267284364', '480316436'], ['72629218', '118450167'], ['106674335', '179250045'], ['336591212', '611690830'], ['226924760', '402506926'], ['221752898', '392737197'], ['161140614', '278508321'], ['294087613', '529311890'], ['59743710', '95479068'], ['198588366', '350046977'], ['72378031', '117996402'], ['353009031', '644164071'], ['248963387', '444950299'], ['328099116', '594469418'], ['192771737', '338485620'], ['321427658', '581306498'], ['216538134', '382966300'], ['143746862', '246581600'], ['217288439', '384380977'], ['156929447', '271398831'], ['252663261', '452331620'], ['203145876', '358876051'], ['153973677', '266000789'], ['339929020', '618472549'], ['247777329', '442603340'], ['339076457', '616744543'], ['117814100', '199004240'], ['321746988', '581919536'], ['338604369', '615811703'], ['144670369', '248350105'], ['339929022', '618472516'], ['67476142', '109027732'], ['156505010', '270633062'], ['204783286', '362003624'], ['165117373', '285783146'], ['263385399', '473156564'], ['230734078', '409721326'], ['138486561', '236714874'], ['294967958', '530967516'], ['250795799', '448618937'], ['68450375', '110838058'], ['268847755', '483299770'], ['180766596', '314938566'], ['316346166', '571530641'], ['222016061', '393230778'], ['37903095', '60196574'], ['100539360', '167818783'], ['24804302', '38406446'], ['269660293', '484865372'], ['38399559', '61021330'], ['37693879', '59808653'], ['66618769', '107434320'], ['330645149', '599625310'], ['147452938', '253731771'], ['70960134', '115449967'], ['250982993', '448990520'], ['148991423', '256669419'], ['107839623', '181451641'], ['355501911', '648332518'], ['351717922', '641884465'], ['69522926', '112825009'], ['93746524', '155417491'], ['315359798', '569680015'], ['185298870', '323596573'], ['216174020', '382283703'], ['200707641', '354162588'], ['327235481', '592807102'], ['150265686', '259067688'], ['70161158', '114004640'], ['241092001', '429636394'], ['208587929', '369068916'], ['194598506', '342105241'], ['347683494', '633968855'], ['349534346', '637634822'], ['359062534', '655080859'], ['39759159', '63112170'], ['198526177', '349928943'], ['196223843', '345408037'], ['65895579', '106136484'], ['37894258', '60142137'], ['147880528', '254547390'], ['72072481', '117447541'], ['256898480', '460712825'], ['149775795', '258137328'], ['146279149', '251453691'], ['67473723', '109021955'], ['358936390', '654840562'], ['172826448', '300071816'], ['258238287', '463302984'], ['58439724', '93301254'], ['331344840', '601070594'], ['56892834', '90829056'], ['142822636', '244929107'], ['172596327', '299644662'], ['255502476', '457884507'], ['345090131', '628848328'], ['272446747', '490159273'], ['70811266', '115185708'], ['154088820', '266213127'], ['38801527', '61724944'], ['275011594', '494266570'], ['351956781', '642433293'], ['249571602', '446152625'], ['254658767', '456186762'], ['56930958', '90764153'], ['308420448', '556432094'], ['265105890', '476128054'], ['319553000', '577650662'], ['204998992', '362409574'], ['337360883', '613260130'], ['59824844', '95618002'], ['349908835', '638361437'], ['46543237', '73818541'], ['372417289', '680521042'], ['37842889', '60070792'], ['35565938', '56093912'], ['238170092', '440470569'], ['184945624', '322908738'], ['180763395', '314932719'], ['347685316', '633976890'], ['372417298', '680521139'], ['350947385', '640380859'], ['351173172', '640808181'], ['375317654', '686104341'], ['350274390', '639080484'], ['361032007', '658849172'], ['358965826', '654892348'], ['352059160', '642540841'], ['357710006', '652460547'], ['352268761', '642935516'], ['359285747', '655502786'], ['361234393', '659232019'], ['349590308', '637747539'], ['355475726', '648289765'], ['352245552', '642906679'], ['360023921', '656918042'], ['361537853', '659806360'], ['348782842', '636154238'], ['346018574', '630672494'], ['356348063', '649835153'], ['350232457', '639001747'], ['359973694', '656823325'], ['352110597', '642639075'], ['360647261', '658074570'], ['348590255', '635770558'], ['349908830', '638360669'], ['352915850', '644004677'], ['357707883', '652455405'], ['346480980', '631587451'], ['350945902', '640378075'], ['348782851', '636154535'], ['347156404', '632936623'], ['360647258', '658074560'], ['366787262', '669754211'], ['352021961', '642468729'], ['369919321', '675749476'], ['358935087', '654837847'], ['358062943', '653139404'], ['361307372', '659366226'], ['355351622', '648096534'], ['358741195', '654463890'], ['351579712', '641607305'], ['351318406', '641090839'], ['354695436', '647011584'], ['348591095', '635771890'], ['350164957', '638864472'], ['360023526', '656917156'], ['351128309', '640722748'], ['356992816', '651064179'], ['346026812', '630689052'], ['349654892', '637870097'], ['359701557', '656311455'], ['351615908', '641679491'], ['346027130', '630689106'], ['348591143', '635772059'], ['350255781', '639039137'], ['345141601', '628945064'], ['358266863', '653547634'], ['344106639', '626940302'], ['337449159', '613433484'], ['342886249', '624488126'], ['342975901', '624666489'], ['336165260', '610828568'], ['339294980', '617198170'], ['339057876', '616705250'], ['341393784', '621482000'], ['346476375', '631578265'], ['337449167', '613436169'], ['345476845', '629603548'], ['342623118', '623971255'], ['341728320', '622163095'], ['338567910', '615744512'], ['340769610', '620194645'], ['339574078', '617765407'], ['337327711', '613191753'], ['337153543', '612835349'], ['339427284', '617466627'], ['336416821', '611335363'], ['337833481', '614229659'], ['341521557', '621744192'], ['338964192', '616516850'], ['381267907', '697612136'], ['351830411', '642097003'], ['339320654', '617245915'], ['336416818', '611331864'], ['338784451', '616162179'], ['341822553', '622353257'], ['337826249', '614205053'], ['342600019', '623921797'], ['339163996', '616926654'], ['337421136', '613387930'], ['339056517', '616702351'], ['335337571', '609169481'], ['337020183', '612563866'], ['337130824', '612790637'], ['339056513', '616701816'], ['346481687', '631588696'], ['339580285', '620140619'], ['336030793', '610562584'], ['342029245', '626321668'], ['335882208', '610269989'], ['342722771', '624158439'], ['342972341', '624658000'], ['336030347', '610562453'], ['343519165', '625768601'], ['343192864', '625100161'], ['336030854', '610562744'], ['340698859', '620049267'], ['343962811', '626658586'], ['340511452', '619673631'], ['337385201', '613309661'], ['335337329', '609169058'], ['337449164', '613435094'], ['341684733', '622081166'], ['343534363', '625801159'], ['385658754', '706050436'], ['336744410', '612010194'], ['343840401', '626416826'], ['343192853', '625100097'], ['337192696', '612917141'], ['337315906', '613164993'], ['335789534', '610081153'], ['337315912', '613165038'], ['335418309', '609329788'], ['337495477', '613539596'], ['335340866', '609175847'], ['327172386', '592674349'], ['334044530', '606538439'], ['335266166', '609022068'], ['328515262', '595309742'], ['332203010', '602828708'], ['327750276', '593813296'], ['323558117', '585475822'], ['330992006', '600343548'], ['333192105', '604854032'], ['328497708', '595394966'], ['337385523', '613310431'], ['332816207', '604084904'], ['337467859', '613481918'], ['333364307', '605144102'], ['334320359', '607099229'], ['333360780', '605198742'], ['327929491', '594153000'], ['333852672', '606146423'], ['334241492', '606938110'], ['326254780', '590851793'], ['340810622', '620273190'], ['330030185', '598361761'], ['333967804', '606381489']]
BLOCK_OBS = {o for o,p in BLOCK_PAIRS}; BLOCK_PHOTOS = {p for o,p in BLOCK_PAIRS}
assert len(BLOCK_OBS)==len(BLOCK_PHOTOS)==468
print('Bloqueio histórico carregado:', len(BLOCK_OBS), 'observações /', len(BLOCK_PHOTOS), 'fotos')

HEADERS={'User-Agent':'RotaOfidica2-AcademicPilot/0.3.0'}
last_req=0.
class ResponseTooLarge(ValueError):
    pass

def fetch(url,max_size=25_000_000):
    global last_req
    if urllib.parse.urlsplit(url).scheme!='https': raise ValueError('HTTPS obrigatório')
    for attempt in range(4):
        time.sleep(max(0,1.2-(time.monotonic()-last_req)))
        last_req=time.monotonic()
        try:
            req=urllib.request.Request(url,headers=HEADERS)
            with urllib.request.urlopen(req,timeout=45) as resp:
                data=resp.read(max_size+1)
                if len(data)>max_size: raise ResponseTooLarge(f'resposta acima do limite de {max_size} bytes')
                return data
        except urllib.error.HTTPError as e:
            if e.code not in {429,500,502,503,504} or attempt==3: raise
            delay=e.headers.get('Retry-After','')
            time.sleep(max(2**(attempt+1),int(delay) if delay.isdigit() else 0))
        except (TimeoutError,urllib.error.URLError):
            if attempt==3: raise
            time.sleep(2**(attempt+1))

def api(path,params):
    return json.loads(fetch(API+path+'?'+urllib.parse.urlencode(params), max_size=64_000_000))
def brazil():
    places=api('/places/autocomplete',{'q':'Brazil','per_page':20})['results']
    exact=[p for p in places if str(p.get('admin_level'))=='0' and p.get('name','').casefold() in {'brazil','brasil'}]
    if len(exact)!=1:
        raise RuntimeError('Não consegui confirmar Brasil: '+str([(p.get('id'),p.get('name'),p.get('admin_level')) for p in places]))
    return exact[0]['id']

# SQLite guarda curadoria e retomada. Não use o diretório para outras tarefas.
db=sqlite3.connect(OUT/'coleta.sqlite')
db.execute('CREATE TABLE IF NOT EXISTS samples (photo_id TEXT PRIMARY KEY, observation_id TEXT UNIQUE, payload TEXT NOT NULL)')
db.execute('CREATE TABLE IF NOT EXISTS rejects (photo_id TEXT, observation_id TEXT, reason TEXT, detail TEXT, PRIMARY KEY(photo_id,observation_id,reason))')
db.commit()
def reject(oid,pid,reason,detail=''):
    db.execute('INSERT OR IGNORE INTO rejects VALUES(?,?,?,?)',(pid,oid,reason,detail))
    db.commit()
def saved():
    return [json.loads(r[0]) for r in db.execute('SELECT payload FROM samples')]
def write_csv(path,rows,columns):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=columns,extrasaction='ignore');w.writeheader();w.writerows(rows)
    tmp.replace(path)
FIELDS=['sample_id','file','source','observation_id','photo_id','taxon_id','ancestor_ids','query_taxon_id','scientific_name','class','model1','model2','observer','date_observed','country','license','attribution','photo_url','observation_url','download_date','width','height','original_sha256','sha256','dhash','edge_score','status','review_reason','split']
def export():
    rows=saved()
    write_csv(OUT/'manifesto.csv',rows,FIELDS)
    write_csv(OUT/'suspeitas.csv',[r for r in rows if r['status']=='review'],FIELDS)
    # Amostra reproduzível de 10% por classe candidata; L integral na fase de revisão.
    sample=[]
    rng=random.Random(SEED)
    for label in TARGETS:
        group=[r for r in rows if r['class']==label and r['status']=='candidate']
        rng.shuffle(group)
        sample.extend(group if label=='L' else group[:(len(group)+9)//10])
    write_csv(OUT/'auditoria_amostral.csv',sample,FIELDS)
    write_csv(OUT/'rejeitadas.csv',[dict(zip(['photo_id','observation_id','reason','detail'],r)) for r in db.execute('SELECT * FROM rejects')],['photo_id','observation_id','reason','detail'])
    counts=Counter(r['class'] for r in rows if r['status']=='candidate')
    stats={'candidatas':dict(counts),'suspeitas':dict(Counter(r['class'] for r in rows if r['status']=='review')),
           'metas_iniciais':TARGETS,'faltantes':{k:max(0,v-counts[k]) for k,v in TARGETS.items()},
           'species':dict(Counter(r['class']+'|'+r['scientific_name'] for r in rows if r['status']=='candidate')),
           'blocked_holdout':len(BLOCK_OBS),'rejeicoes':dict(db.execute('SELECT reason,count(*) FROM rejects GROUP BY reason'))}
    (OUT/'resumo.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps({k:v for k,v in stats.items() if k!='species'},indent=2,ensure_ascii=False))

def normalize(data):
    original=hashlib.sha256(data).hexdigest()
    with Image.open(io.BytesIO(data)) as im: im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im=ImageOps.exif_transpose(im).convert('RGB')
        w,h=im.size
        if min(w,h)<300: raise ValueError('dimensao_menor_300')
        im.thumbnail((1024,1024),Image.Resampling.LANCZOS)
        w,h=im.size
        if min(w,h)<300: raise ValueError('dimensao_menor_300')
        # Conversão sem EXIF; tamanho/dimensões guardados correspondem à cópia.
        gray=im.convert('L')
        pix=list(gray.resize((9,8),Image.Resampling.LANCZOS).getdata())
        dh=0
        for y in range(8):
            for x in range(8): dh=(dh<<1)|int(pix[y*9+x]>pix[y*9+x+1])
        edge=ImageStat.Stat(gray.resize((256,256)).filter(ImageFilter.FIND_EDGES).crop((1,1,255,255))).mean[0]
        buffer=io.BytesIO()
        im.save(buffer,format='JPEG',quality=92,optimize=True)
    data2=buffer.getvalue()
    return data2,original,hashlib.sha256(data2).hexdigest(),f'{dh:016x}',w,h,edge

def close_hash(a,b):
    return (int(a,16)^int(b,16)).bit_count()<=4

def photo_url(p):
    # Só URLs verificáveis de imagem no bucket oficial, sem consultas no servidor de imagens do site.
    u=urllib.parse.urlsplit(p.get('url',''))
    if u.scheme!='https' or u.hostname!='inaturalist-open-data.s3.amazonaws.com': return None
    parts=u.path.split('/')
    if len(parts)!=4 or parts[1]!='photos' or parts[2]!=str(p['id']): return None
    ext=parts[3].rsplit('.',1)[-1].lower()
    if ext not in {'jpg','jpeg','png','webp','gif'}: return None
    return f'{S3}/photos/{p["id"]}/large.{ext}'

SERPENTES_ID = 85553  # iNaturalist: suborder Serpentes
ANIMALIA_ID = 1
RANKS = {'Serpentes':'suborder','Teiidae':'family','Anguidae':'family','Amphisbaenidae':'family',
         'Gymnophiona':'order','Anura':'order','Anguilliformes':'order'}
TAXON_DETAILS = {}
def lineage(taxon):
    ids=taxon.get('ancestor_ids') or taxon.get('ancestry')
    if isinstance(ids,str): ids=ids.split('/')
    return {int(x) for x in (ids or []) if str(x).isdigit()}
def complete_lineage(taxon):
    tid=int(taxon['id'])
    ids=lineage(taxon)
    if not ids:
        if tid not in TAXON_DETAILS:
            results=api(f'/taxa/{tid}',{})['results']
            if len(results)!=1 or int(results[0]['id'])!=tid:
                raise ValueError(f'Identidade taxonômica não confirmada: {tid}')
            TAXON_DETAILS[tid]=lineage(results[0])
        ids=TAXON_DETAILS[tid]
    return ids
def resolve_taxon(name,label):
    if name=='Serpentes':
        r=api(f'/taxa/{SERPENTES_ID}',{})['results']
        if len(r)!=1 or r[0].get('name')!='Serpentes' or r[0].get('rank')!='suborder':
            raise ValueError('ID Serpentes não confirmado')
        return SERPENTES_ID
    root=ANIMALIA_ID if label=='N' else SERPENTES_ID
    rank=RANKS.get(name,'genus')
    result=api('/taxa',{'q':name,'rank':rank,'taxon_id':root,'is_active':'true','per_page':30})['results']
    matches=[]
    for t in result:
        if t.get('name','').casefold()!=name.casefold() or t.get('rank')!=rank or t.get('is_active') is False: continue
        ids=complete_lineage(t)
        if root in ids and (label!='N' or SERPENTES_ID not in ids): matches.append(int(t['id']))
    if len(set(matches))!=1:
        raise ValueError(f'Táxon sem resolução taxonômica unívoca: {name}, {matches}')
    return matches[0]
def label_ok(label,taxon):
    name=taxon.get('name','')
    if taxon.get('rank')!='species' or len(name.split())!=2: return False
    ids=lineage(taxon)
    if not ids: return False
    query_id=taxon.get('query_taxon_id')
    if query_id is None or int(query_id) not in ids: return False
    actual=MEDICAL.get(name.split()[0])
    is_snake=SERPENTES_ID in ids
    if label=='N': return ANIMALIA_ID in ids and not is_snake
    if label=='O': return is_snake and actual is None
    return is_snake and actual==label

def collect_candidates(place):
    groups=defaultdict(dict)
    queries=[]
    diagnostic=Counter()
    resolved={}
    for label,taxa in TAXA.items():
        for taxon in taxa:
            try:
                taxon_id=resolve_taxon(taxon,label)
            except ValueError as exc:
                diagnostic[f'{label}|{taxon}|unresolved_taxon']+=1
                print('Consulta bloqueada:',exc,flush=True);continue
            resolved[taxon]=taxon_id
            print('Táxon confirmado:',taxon,taxon_id,flush=True)
            # Reduce page size and restart this taxon if a response is too large.
            for page_size in API_PAGE_SIZES:
                try:
                    for page in range(1,(OBS_PER_TAXON+page_size-1)//page_size+1):
                        params={'taxon_id':taxon_id,'place_id':place,'quality_grade':'research','photo_license':'cc0,cc-by',
                                'rank':'species','per_page':page_size,'page':page,'order_by':'id','order':'desc'}
                        query={'class':label,'query':params}
                        queries.append(query)
                        print(label,taxon,'consultando página',page,'com até',page_size,'registros',flush=True)
                        try:
                            result=api('/observations',params)
                        except ResponseTooLarge:
                            query['status']='response_too_large'
                            raise
                        query['status']='ok'
                        print(label,taxon,'página',page,'—',len(result['results']),'registros',flush=True)
                        for obs in result['results']:
                            oid=str(obs['id'])
                            prefix=f'{label}|{taxon}|'
                            diagnostic[prefix+'returned']+=1
                            if oid in BLOCK_OBS:
                                diagnostic[prefix+'holdout_blocked']+=1;continue
                            if obs.get('quality_grade')!='research':
                                diagnostic[prefix+'quality_grade']+=1;continue
                            t=obs.get('taxon') or {}
                            if not t.get('id') or t.get('rank')!='species':
                                diagnostic[prefix+'missing_or_non_species_taxon']+=1;continue
                            t['ancestor_ids']=sorted(complete_lineage(t))
                            t['query_taxon_id']=taxon_id
                            if not label_ok(label,t):
                                diagnostic[prefix+'lineage_or_label_rejected']+=1;continue
                            diagnostic[prefix+'eligible']+=1
                            groups[label][oid]=obs
                        if len(result['results'])<page_size: break
                    break
                except ResponseTooLarge as exc:
                    if page_size==API_PAGE_SIZES[-1]:
                        raise RuntimeError(f'{taxon}: resposta ainda grande com {page_size} registros') from exc
                    print('Resposta grande; reduzindo paginação e retomando o táxon.',flush=True)
                    continue
    (OUT/'taxonomia_diagnostico.json').write_text(json.dumps({'taxa_resolvidos':resolved,'contagens':dict(diagnostic)},indent=2),encoding='utf8')
    print('Diagnóstico taxonômico:',dict(diagnostic),flush=True)
    (OUT/'consultas.json').write_text(json.dumps(queries,indent=2),encoding='utf8')
    # Shuffle determinístico do universo consultado; não é amostragem nacional representativa.
    result={}
    rng=random.Random(SEED)
    for label in TARGETS:
        population=list(groups[label].values());rng.shuffle(population)
        result[label]=population[:MAX_CANDIDATES//len(TARGETS)]
    # Cache reduz consultas se sessão for interrompida. Remover coordenadas e campos desnecessários.
    result={label:[{'id':o['id'],'quality_grade':o['quality_grade'],'taxon':{k:o['taxon'].get(k) for k in ['id','name','rank','ancestor_ids','query_taxon_id']},
                    'observed_on':o.get('observed_on'),'user':{'login':(o.get('user') or {}).get('login')},
                    'photos':[{k:p.get(k) for k in ['id','url','license_code','attribution']} for p in o.get('photos',[])]}
                   for o in items] for label,items in result.items()}
    tmp=OUT/'candidatos_api_v030.tmp';tmp.write_text(json.dumps(result,ensure_ascii=False),encoding='utf8');tmp.replace(OUT/'candidatos_api_v030.json')
    return result

def run(groups):
    rows=saved()
    for r in rows:
        p=OUT/r['file']
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
            raise RuntimeError('Arquivo ausente ou alterado: '+str(p))
    obs_done={r['observation_id'] for r in rows}|BLOCK_OBS
    photos_done={r['photo_id'] for r in rows}|BLOCK_PHOTOS
    original_hashes={r['original_sha256'] for r in rows}
    hashes={r['sha256'] for r in rows}
    perceptual=[r['dhash'] for r in rows]
    counts=Counter(r['class'] for r in rows if r['status']=='candidate')
    species=Counter((r['class'],r['scientific_name']) for r in rows if r['status']=='candidate')
    perm_rejected={r[0] for r in db.execute("SELECT photo_id FROM rejects WHERE reason IN ('invalid_image','exact_duplicate')")}
    used=sum(p.stat().st_size for p in Path('/kaggle/working').rglob('*') if p.is_file())
    attempts=0
    # Intercalar classes garante prioridade também a L e E.
    iters={k:iter(groups.get(k,[])) for k in TARGETS}
    active=set(TARGETS)
    while active and attempts<MAX_ATTEMPTS:
        for label in TARGETS:
            if label not in active: continue
            if counts[label]>=TARGETS[label]:
                active.discard(label);continue
            obs=next(iters[label],None)
            if obs is None:
                active.discard(label);continue
            if attempts>=MAX_ATTEMPTS: break
            oid=str(obs['id']);tax=obs['taxon'];name=tax['name']
            if obs.get('quality_grade')!='research' or oid in obs_done or not label_ok(label,tax) or species[label,name]>=SPECIES_CAP[label]: continue
            for p in obs.get('photos',[]):
                pid=str(p['id']); lic=p.get('license_code'); attr=p.get('attribution')
                if pid in photos_done or pid in perm_rejected or lic not in LICENSES or not attr: continue
                url=photo_url(p)
                if not url: continue
                attempts+=1
                try: raw=fetch(url)
                except urllib.error.HTTPError as e:
                    if e.code in {403,404}: reject(oid,pid,'unavailable',str(e));continue
                    raise
                try: data,orig,sha,dh,w,h,edge=normalize(raw)
                except Exception as e:
                    reject(oid,pid,'invalid_image',str(e));perm_rejected.add(pid);continue
                if orig in original_hashes or sha in hashes:
                    reject(oid,pid,'exact_duplicate');perm_rejected.add(pid);continue
                reasons=[]
                if any(close_hash(dh,h) for h in perceptual): reasons.append('possible_visual_duplicate')
                if edge<3.0: reasons.append('low_edge_score_exploratory')
                status='review' if reasons else 'candidate'
                if used+len(data)>MAX_STORAGE or shutil.disk_usage(OUT).free<len(data)+100_000_000:
                    print('Margem de armazenamento atingida.');return
                folder=OUT/('suspeitas' if reasons else 'candidatas')/label
                folder.mkdir(parents=True,exist_ok=True)
                filepath=folder/f'inat_{pid}.jpg'
                row={'sample_id':f'inat:{pid}','file':str(filepath.relative_to(OUT)),
                    'source':'iNaturalist Open Data','observation_id':oid,'photo_id':pid,'taxon_id':tax.get('id'),'ancestor_ids':json.dumps(tax.get('ancestor_ids')),'query_taxon_id':tax.get('query_taxon_id'),
                    'scientific_name':name,'class':label,'model1':'non_snake' if label=='N' else 'snake',
                    'model2':label if label in {'B','C','E','L'} else 'out_of_scope',
                    'observer':(obs.get('user') or {}).get('login'),'date_observed':obs.get('observed_on'),'country':'Brazil',
                    'license':lic,'attribution':attr,'photo_url':url,'observation_url':f'https://www.inaturalist.org/observations/{oid}',
                    'download_date':datetime.now(timezone.utc).isoformat(),'width':w,'height':h,
                    'original_sha256':orig,'sha256':sha,'dhash':dh,'edge_score':round(edge,3),
                    'status':status,'review_reason':';'.join(reasons),'split':'unassigned_development'}
                filepath.write_bytes(data)
                db.execute('INSERT INTO samples VALUES(?,?,?)',(pid,oid,json.dumps(row,ensure_ascii=False)));db.commit()
                used+=len(data);obs_done.add(oid);photos_done.add(pid);original_hashes.add(orig);hashes.add(sha);perceptual.append(dh)
                if status=='candidate':
                    counts[label]+=1;species[label,name]+=1
                    if counts[label]%10==0: print('Progresso:',dict(counts))
                break # uma foto por observação, inclusive suspeitas
    print('Tentativas nesta execução:',attempts)

cache=OUT/'candidatos_api_v030.json'
try:
    if cache.exists(): groups=json.loads(cache.read_text(encoding='utf8'))
    else:
        place=brazil();print('Brasil confirmado; place_id:',place)
        groups=collect_candidates(place)
    run(groups)
finally:
    export()
