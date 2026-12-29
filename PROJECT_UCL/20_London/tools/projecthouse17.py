"""Check the 12-chapter re-cut through the local macOS player.
The shared projection binary also serves earlier releases. Keep the
earlier screen receipts valid and add only the two current bindings.
"""
import argparse
import projection17 as AV
L=AV.folder.parent/'OpenHouse'
def view(w,check):
 edition=AV.read(L/f'Movie{w}.json')
 target=AV.D/edition['file']
 assert target.is_file() and target.is_relative_to(AV.V)
 assert edition['report']['width']==w and edition['report']['height']==w*9//16
 assert edition['report']['sha256']==AV.sha(target)
 key='open'+str(w)
 AV.shows[key]=(target,6912,w,w*9//16,8)
 AV.validate(key,check)
 evidence=AV.read(AV.folder/(key+'.json'))['decode']
 assert evidence['video']['frames']==6912
 assert abs(evidence['audio']['stereo_samples']-13824000)<=2048
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--uhd',action='store_true');p.add_argument('--check',action='store_true')
 a=p.parse_args();view(3840 if a.uhd else 1920,a.check)
