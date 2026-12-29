import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import licence_check as L
u='https://upload.wikimedia.org/wikipedia/commons/9/96/Petits_farcis_ni%C3%A7ois.jpg'
pg=lambda **k:{'title':'File:x','categories':[{'title':c} for c in k.pop('cats',[])],'imageinfo':[{'descriptionurl':'https://commons.wikimedia.org/wiki/File:Petits_farcis_ni%C3%A7ois.jpg','sha1':'abc','extmetadata':{a:{'value':b} for a,b in dict(dict(LicenseShortName='CC0',License='cc0',Artist='<a>Ana</a>',AttributionRequired='false'),**k).items()}}]}
ok=1
def T(n,c):
    global ok; ok&=bool(c); print('OK  ' if c else 'FAIL',n)
ev,w=L.judge(pg()); T('clear CC0 accepted',w=='')
T('public domain accepted',L.judge(pg(LicenseShortName='Public domain',License='pd'))[1]=='')
T('CC BY-SA refused',L.judge(pg(LicenseShortName='CC BY-SA 4.0',License='cc-by-sa-4.0',AttributionRequired='true'))[1])
T('no licence refused',L.judge(pg(LicenseShortName='',License=''))[1]); T('deletion request refused',L.judge(pg(cats=['Category:Deletion requests December 2026']))[1])
T('no author refused',L.judge(pg(Artist=''))[1]); T('missing page refused',L.judge({'missing':''})[1])
T('entry with proof accepted',L.acceptable(u,{'licence':'CC0','evidence':ev})==''); T('CC0 without proof refused',L.acceptable(u,{'licence':'CC0'}))
T('proof of another file refused',L.acceptable('https://upload.wikimedia.org/wikipedia/commons/1/1e/Autre.jpg',{'licence':'CC0','evidence':ev}))
T('CC BY entry refused',L.acceptable(u,{'licence':'CC BY 4.0','evidence':ev})); T('no licence entry refused',L.acceptable(u,{}))
T('Unsplash+ (paid) refused',L.acceptable('https://plus.unsplash.com/premium_photo-1',{'licence':'Unsplash License'})); T('Unsplash still accepted',L.acceptable('https://images.unsplash.com/photo-1',{'licence':'Unsplash License – x'})=='')
print('ALL PASSED' if ok else 'FAILURES'); sys.exit(not ok)
