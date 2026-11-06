"""Read installed validation API and dataset configuration; no timings."""
import inspect
from pathlib import Path
import ultralytics
from ultralytics.models.yolo.segment import SegmentationValidator

if __name__=='__main__':
    root=Path('C:/sponge')
    (root/'validator_source.txt').write_text(inspect.getsource(SegmentationValidator)+'\n'+inspect.getsource(SegmentationValidator.__mro__[1]),encoding='utf-8')
    print((Path(ultralytics.__file__).parent/'cfg/datasets/coco.yaml').read_text(encoding='utf-8'))
