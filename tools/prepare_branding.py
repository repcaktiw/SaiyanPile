"""Copy the supplied artwork unchanged; derive multi-resolution Windows ICO."""
import argparse
from pathlib import Path
import shutil
from PIL import Image


def prepare(source, destination):
    destination.mkdir(parents=True,exist_ok=True)
    with Image.open(source) as image:
        if image.width!=image.height:
            raise ValueError('Grafika ikony powinna być kwadratowa; nie przycinamy logo automatycznie.')
        image.convert('RGBA').save(destination/'app.ico',format='ICO',
                                  sizes=[(n,n) for n in (16,20,24,32,40,48,64,96,128,256)])
    shutil.copyfile(source,destination/'app.png')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--destination',type=Path,default=Path(__file__).resolve().parents[1]/'saiyanpile/assets')
    args=parser.parse_args()
    prepare(args.source,args.destination)
