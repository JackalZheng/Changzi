import sys, os
from PIL import Image, ImageDraw, ImageFont
import os
PLAIN=bool(os.environ.get('CZ_BASE','').startswith('IansuiMOE'))
OUT=sys.argv[1]; NEW=OUT+'/NotoSansCJK-Regular.ttc'; NEWS=OUT+'/NotoSerifCJK-Regular.ttc'; OLD='phone/NotoSansCJK-Regular.ttc'
os.makedirs(OUT+'/samples',exist_ok=True)
LAB=ImageFont.truetype(NEW,22,index=3)
def sheet(fn,title,rows,size=40,W=1500):
    H=90+len(rows)*(size*2+60)
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    d.text((20,20),title,font=ImageFont.truetype(NEW,30,index=3),fill='black')
    y=80
    for label,text,idx,lang in rows:
        d.text((20,y),label,font=LAB,fill=(150,0,0))
        for k,(path,tag) in enumerate(((OLD,'Noto（手機原檔）'),(NEW,'新檔'))):
            f=ImageFont.truetype(path,size,index=idx,layout_engine=ImageFont.Layout.RAQM)
            yy=y+28+k*(size+18)
            d.text((20,yy+size//3),tag,font=LAB,fill=(0,90,160))
            d.text((240,yy),text,font=f,fill='black',language=lang)
            # baseline guide
            asc,desc=f.getmetrics(); d.line((240,yy+asc,W-20,yy+asc),fill=(220,220,255))
        y+=size*2+60
    im.save(OUT+'/samples/'+fn); print(fn,im.size)
sheet('01_zh-Hant_TC_face3.png','繁體中文（TC 面 index 3，zh-Hant）',[
 ('常用字＋標點','臺灣的天氣很好，我們一起去台北101吃牛肉麵！「颱風」來了。',3,'zh-Hant'),
 ('詞組規則（台風→颱風）','台風、櫃檯、一簡多繁：后天、乾杯、干涉。',3,'zh-Hant'),
 ('全形符號','（）【】《》〈〉『』…—～＠＃％＆＊＋＝｜￥￦㈱㍿',3,'zh-Hant'),
 ('相容漢字別名','\uF900\uF901\uF902\uF903\uFA0E\uFA0F\uFA10 → 豈更車賈',3,'zh-Hant')])
sheet('02_zh-Hans_SC_face2.png','簡體中文（SC 面 index 2，zh-Hans；'+('plain 版保留簡體字形' if PLAIN else '-S 會顯示成繁體字形')+'）',[
 ('簡體句子','这是一个简体中文的句子，们说话、门开了、后来发现头发乱了。书东买车长问间见热爱现开关马鸟鱼龙。',2,'zh-Hans'),
 ('數字與英文混排','Android 15 系统字体测试 ABC abc 0123456789',2,'zh-Hans')])
sheet('03_ja_JP_face0_Klee.png','日本語（JP 面 index 0；漢字・假名改用 Klee One SemiBold）',[
 ('ひらがな・カタカナ','あいうえお かきくけこ アイウエオ ガギグゲゴ ァィゥェォッャュョ',0,'ja'),
 ('日本字形漢字','今日は東京で天気予報を見ました。国・図・学・広・骨・直・角・写',0,'ja'),
 ('約物','「こんにちは」、『日本語』。…—～！？',0,'ja')])
sheet('04_ko_KR_face1_LXGW-KR.png','한국어（KR 面 index 1；諺文改用 霞鶩文楷 KR Regular）',[
 ('한글','대한민국 서울특별시 안녕하세요. 감사합니다. 훈민정음 가나다라마바사',1,'ko'),
 ('漢字混排・字母','大韓民國 한국어 ㄱㄴㄷㄹㅁㅂ ㅏㅑㅓㅕ ㈀㈁㉠㉡ ￦',1,'ko'),
 ('組合字母（Noto 補）','\u1100\u1161 \u1112\u1161\u11ab \u3164 \u302e\u302f',1,'ko')])
sheet('05_symbols.png','符號（TC 面）',[
 ('帶圈／括號','①②③⑩⑳㉑㊀㊁㊣㈠㈡ⓐⓑ🄐🄑🅐',3,'zh-Hant'),
 ('CJK 相容／單位','㌀㌔㍉㍍㎏㎞㏄㋀㋉🈀🈁🈂',3,'zh-Hant'),
 ('箭頭／方塊／數學','←↑→↓⇒⇔∀∃∈∑√∞≒≠≦≧┌┬┐├┼┤■□▲△●○◎★☆',3,'zh-Hant'),
 ('小型／直排變體','﹐﹑﹒﹔﹕﹖﹗︐︑︒︓︔︕︖',3,'zh-Hant')])
sheet('06_extB.png','CJK Ext B 罕用字（香港字等；TW-Kai／霞鶩補）',[
 ('Ext B 混常用字','𠀋𠀍𠂉𠂢𠃌𠍁𠕇𠘨𠜎𠢕𡃁𡈽𡏟𡗗𡚸𡤓𢁋 香港𨋢𥚃𧨾',4,'zh-HK'),
 ('Ext B（全字庫）','𠀀𠀁𠀂𠀃𠀄𠀅𠀆𠀇𠀈𠀉 中文字',3,'zh-Hant')])
# vertical sample (raqm ttb)
im=Image.new('RGB',(700,900),'white'); d=ImageDraw.Draw(im)
d.text((20,10),'直排（左：Noto，右：新檔 TC／JP）',font=LAB,fill='black')
for x,(p,i,l,t) in zip((560,420,280,140),((OLD,3,'zh-Hant','「颱風」來了，我們回家。'),(NEW,3,'zh-Hant','「颱風」來了，我們回家。'),(OLD,0,'ja','「今日は」、晴れ。ッャ'),(NEW,0,'ja','「今日は」、晴れ。ッャ'))):
    f=ImageFont.truetype(p,48,index=i,layout_engine=ImageFont.Layout.RAQM)
    d.text((x,60),t,font=f,fill='black',direction='ttb',language=l)
im.save(OUT+'/samples/07_vertical.png'); print('07')
# NotoSerifCJK filename drop-in (same single Song-style typeface as NotoSansCJK; dual files only replace both Android names)
OLD='phone/NotoSerifCJK-Regular.ttc'; NEW=NEWS
sheet('08_serif_TC.png','NotoSerifCJK 檔名取代版（與 NotoSansCJK 檔同為常字單一字體／宋體風格，行高 Option 1A 1044/-282）',[
 ('Serif 檔名 TC','臺灣的天氣很好，我們一起去台北101吃牛肉麵！',3,'zh-Hant'),
 ('Serif 檔名 JP','今日は東京で天気予報を見ました。',0,'ja'),
 ('Serif 檔名 KR','대한민국 서울특별시 안녕하세요.',1,'ko')])
OLD='phone/NotoSansCJK-Regular.ttc'; NEW=OUT+'/NotoSansCJK-Regular.ttc'
sheet('09_fill_sources_size_check.png','補字來源大小對齊（每列夾在常字「永」之間）',[
 ('霞鶩文楷 KR：韓文','永갹꾓뎺몜믻쌏쥩즸永대한민국永',1,'ko'),
 ('霞鶩文楷 TC：符號／越南文','永ẦỢ⏇➓㆑㎨﹟﹤🄾🅣🅲永',3,'zh-Hant'),
 ('霞鶩文楷：Ext B','永𠏹𡌛𢎭𣷓𤘩𦀗𧰼𧲸永',3,'zh-Hant'),
 ('全字庫楷體：Ext B','永𠌥𠹺𡟻𣏹𣠺𤨓𦖤𦜖永',3,'zh-Hant'),
 ('Noto（最後備援）：組合字母','永ᄆᄡᅂᅹᆄᆽꥲힸힾ永',1,'ko')])
