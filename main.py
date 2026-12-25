"""A completely procedural, supersampled illustration. Pillow is the only dependency."""
import os
import re
from PIL import Image, ImageDraw, ImageFilter

S = 2
W = H = 1024
im = Image.new('RGB', (W*S, H*S))
d = ImageDraw.Draw(im)


def box(b):
    return tuple(round(v*S) for v in b)


def ellipse(b, fill, outline=None, width=1):
    d.ellipse(box(b), fill=fill, outline=outline, width=round(width*S))


def line(points, fill, width):
    d.line([(round(x*S), round(y*S)) for x, y in points], fill=fill,
           width=round(width*S), joint='curve')


def points(spec):
    """Flatten a small absolute SVG-path subset into a smooth polygon."""
    t = re.findall(r'[MLCQZ]|-?\d*\.?\d+', spec)
    out = []
    i = 0
    p = (0, 0)
    while i < len(t):
        op = t[i]
        i += 1
        if op == 'Z':
            out.append(out[0])
            continue
        n = {'M': 2, 'L': 2, 'Q': 4, 'C': 6}[op]
        a = list(map(float, t[i:i+n]))
        i += n
        if op in ('M', 'L'):
            p = tuple(a)
            out.append(p)
        else:
            start = p
            for j in range(1, 41):
                u = j/40
                v = 1-u
                if op == 'C':
                    p = (v**3*start[0]+3*v*v*u*a[0]+3*v*u*u*a[2]+u**3*a[4],
                         v**3*start[1]+3*v*v*u*a[1]+3*v*u*u*a[3]+u**3*a[5])
                else:
                    p = (v*v*start[0]+2*v*u*a[0]+u*u*a[2],
                         v*v*start[1]+2*v*u*a[1]+u*u*a[3])
                out.append(p)
    return out


def path(spec, fill=None, stroke=None, width=1):
    p = [(round(x*S), round(y*S)) for x, y in points(spec)]
    if fill:
        d.polygon(p, fill=fill)
    if stroke:
        d.line(p, fill=stroke, width=round(width*S), joint='curve')


def grad(spec, top, bottom, stroke=None, width=1):
    p = points(spec)
    xs, ys = zip(*p)
    x0, y0 = int(min(xs)*S), int(min(ys)*S)
    x1, y1 = int(max(xs)*S)+2, int(max(ys)*S)+2
    mask = Image.new('L', (x1-x0, y1-y0))
    ImageDraw.Draw(mask).polygon([(round(x*S)-x0, round(y*S)-y0) for x, y in p], fill=255)
    layer = Image.new('RGB', mask.size)
    ld = ImageDraw.Draw(layer)
    for y in range(layer.height):
        f = y/max(1, layer.height-1)
        c = tuple(round(a*(1-f)+b*f) for a, b in zip(top, bottom))
        ld.line((0,y,layer.width,y), fill=c)
    im.paste(layer, (x0, y0), mask)
    if stroke:
        path(spec, stroke=stroke, width=width)


def soft_ellipse(b, color, opacity, blur):
    # Blur coverage only: blurring transparent RGB creates dirty gray fringes.
    mask = Image.new('L', im.size)
    ImageDraw.Draw(mask).ellipse(box(b), fill=opacity)
    mask = mask.filter(ImageFilter.GaussianBlur(blur*S))
    im.paste(color, (0,0,im.width,im.height), mask)


def soft_path(spec, color, opacity, width, blur):
    mask = Image.new('L', im.size)
    ld = ImageDraw.Draw(mask)
    ld.line([(round(x*S), round(y*S)) for x,y in points(spec)],
            fill=opacity, width=round(width*S), joint='curve')
    mask = mask.filter(ImageFilter.GaussianBlur(blur*S))
    im.paste(color, (0,0,im.width,im.height), mask)


# Quiet, sunlit kitchen: the wall deliberately contains no distracting props.
for y in range(H*S):
    f = y/(H*S)
    d.line((0,y,W*S,y), fill=(round(251-29*f),round(242-27*f),round(222-28*f)))
path('M 0 77 L 420 0 L 707 0 L 0 549 Z', '#fff6df')
path('M 0 115 L 352 33 L 371 32 L 0 139 Z', '#f2e6ce')
line([(0,559),(1024,559)], '#d0b28c', 6)
for y in range(562*S,H*S):
    f = (y/S-562)/(1024-562)
    d.line((0,y,W*S,y),fill=(round(204+24*f),round(155+22*f),round(104+26*f)))
# Long restrained wood grain, kept out of the face.
for spec in [
    'M 0 640 C 170 624 224 646 393 634 C 646 617 852 630 1024 612',
    'M 0 741 C 151 727 214 745 367 736 C 625 714 819 741 1024 715',
    'M 0 941 C 251 910 415 961 618 935 C 805 916 914 930 1024 919',
    'M 0 981 C 189 963 304 978 430 971',
    'M 853 583 C 909 586 969 572 1024 576']:
    path(spec,stroke='#bf925f',width=2)
path('M 35 882 C 75 867 131 872 149 883 C 115 896 66 894 35 882 Z',stroke='#c69865',width=2)
path('M 65 882 C 88 877 114 880 123 883',stroke='#c69865',width=1)
soft_ellipse((163,779,598,896),(82,47,21),76,20)
soft_ellipse((605,753,978,910),(75,41,23),64,18)

# The evidence: a broad, rich coffee puddle in front of the mug.
puddle = 'M 610 801 C 644 773 711 781 750 794 C 800 780 878 790 908 820 C 949 836 950 868 917 880 C 892 892 860 889 833 900 C 777 921 710 899 690 889 C 649 893 605 880 615 860 C 571 848 578 815 610 801 Z'
grad(puddle,(112,61,33),(62,33,23),'#66391f',2)
path('M 603 824 C 628 807 664 808 689 811',stroke='#cf9460',width=4)
path('M 703 881 C 746 898 795 899 827 889',stroke='#b17b4c',width=3)
# Broad reflected light and smaller sharp glints distinguish liquid from wood.
soft_ellipse((819,849,905,871),(246,210,155),45,5)
path('M 832 859 C 854 864 879 861 893 856',stroke='#d5ad76',width=4)
path('M 840 866 Q 863 870 879 865',stroke='#a87a4e',width=2)
path('M 619 821 Q 639 814 654 816',stroke='#ebc994',width=2)
ellipse((885,879,902,887),'#714126')
ellipse((924,895,936,901),'#815033')

# Coffee paw prints curve around the cat; front paws remain perfectly clean.
def paw(x,y,angle=0,scale=1):
    layer = Image.new('RGBA',(96,96))
    pd = ImageDraw.Draw(layer)
    pd.ellipse((32,43,65,72),fill=(93,52,29,210))
    for b in [(17,28,33,46),(35,17,50,38),(55,19,70,39),(70,33,83,49)]:
        pd.ellipse(b,fill=(93,52,29,210))
    layer = layer.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    layer = layer.resize((round(layer.width*.53*S*scale),round(layer.height*.53*S*scale)),Image.Resampling.LANCZOS)
    im.paste(layer,(round(x*S-layer.width/2),round(y*S-layer.height/2)),layer)
for args in [(631,899,-60,.85),(559,922,-83,.85),(480,933,-92,.81),
             (397,934,-95,.78),(310,917,-112,.75),(239,882,-140,.73),
             (203,829,177,.70),(216,776,145,.66)]:
    paw(*args)

# Tail, drawn behind the body, curls into the incriminating coffee.
tail='M 457 744 C 513 747 521 802 570 825 C 613 845 653 808 690 822 C 717 832 718 861 698 871 C 663 889 604 886 554 863 C 488 832 475 803 445 806 Z'
grad(tail,(235,153,56),(199,103,32),'#aa612b',2)
for spec in ['M 518 790 Q 518 814 502 824','M 549 818 Q 545 839 534 848','M 581 834 Q 578 855 570 866','M 615 835 Q 613 858 610 875']:
    path(spec,stroke='#b86b2b',width=11)
path('M 671 820 C 694 819 714 832 711 849 C 710 867 691 875 676 877 C 681 858 673 845 660 838 Z','#673c25')
path('M 678 831 Q 695 830 701 841',stroke='#b48654',width=3)

# Upright, rounded body and pristine bib.
body='M 265 462 C 218 516 224 588 218 653 C 209 714 207 786 241 822 C 275 853 425 860 483 825 C 516 804 497 733 480 678 C 471 607 481 527 440 477 Z'
grad(body,(241,169,70),(207,116,37),'#b56c30',2)
path('M 242 575 C 267 583 282 601 284 617 C 257 612 245 607 229 602 Z','#c17b32')
path('M 227 641 C 257 645 269 660 273 677 C 250 675 235 671 222 666 Z','#bd732e')
path('M 476 579 C 453 588 444 604 443 620 C 461 612 473 610 480 607 Z','#bc702a')
path('M 485 653 C 463 656 451 670 451 685 L 492 678 Z','#b9702e')
bib='M 291 484 C 320 513 395 518 426 480 C 443 528 429 561 413 597 C 406 620 401 656 375 691 C 353 665 336 647 322 616 C 305 579 279 546 291 484 Z'
grad(bib,(255,243,206),(249,218,161))
path('M 281 640 C 271 687 280 752 289 791',stroke='#c18342',width=3)
path('M 432 639 C 444 691 435 753 430 795',stroke='#ba7835',width=3)
# Two clean front paws, tucked flush together like a model citizen.
grad('M 283 763 C 281 780 279 794 268 809 C 257 834 281 849 320 846 C 345 845 356 833 356 812 L 350 771 Q 316 780 283 763 Z',(251,225,173),(255,241,209),'#b67e42',2)
grad('M 360 771 L 357 812 C 355 835 369 847 399 846 C 433 846 452 835 442 815 C 431 798 431 781 428 763 Q 392 779 360 771 Z',(251,225,173),(255,241,209),'#b67e42',2)
for x in (291,308,391,408):
    path(f'M {x} 827 Q {x-2} 835 {x} 839',stroke='#d3b17b',width=2)

# Ears: forward and attentive, not pinned back.
grad('M 222 330 C 199 283 185 223 205 190 C 243 198 280 237 296 266 Z',(245,171,78),(215,126,46),'#a96832',3)
grad('M 411 265 C 439 224 473 195 505 196 C 519 232 502 301 485 332 Z',(243,169,76),(213,124,42),'#a96832',3)
path('M 219 216 C 241 226 259 250 270 270 L 230 296 C 220 269 216 239 219 216 Z','#d78d79')
path('M 481 221 C 460 235 447 252 435 274 L 478 295 C 487 264 491 238 481 221 Z','#d78d79')
path('M 226 232 Q 245 252 249 273',stroke='#efb09a',width=5)
path('M 478 237 Q 462 254 458 275',stroke='#efb09a',width=5)

# Oversized head; the soft cheek silhouette keeps the cat appealing.
head='M 236 282 C 268 251 314 246 354 247 C 410 243 458 262 480 295 C 505 327 503 374 512 398 L 496 395 L 505 416 L 487 413 C 484 463 432 502 369 507 C 298 511 242 483 224 439 L 209 438 L 217 417 L 203 420 C 219 396 207 318 236 282 Z'
grad(head,(250,180,79),(228,142,54),'#b87434',2)
# Forehead tabby markings: a gentle M rather than a scowl.
path('M 306 255 C 305 278 317 294 326 304 C 331 287 333 272 331 250 Z','#bc7130')
path('M 344 248 C 344 271 350 291 357 303 C 365 284 370 263 368 248 Z','#ba6c2c')
path('M 385 251 C 382 272 382 287 387 302 C 399 285 407 268 407 257 Z','#bc7130')
for spec in [
    'M 218 345 C 236 346 247 353 254 362 L 219 363 Z',
    'M 215 380 C 232 377 246 382 253 391 L 216 399 Z',
    'M 493 345 C 476 346 468 353 461 362 L 497 365 Z',
    'M 501 380 C 481 378 469 385 462 394 L 498 401 Z']:
    path(spec,'#bf772f')
# Pale cheek patches support the enormous eyes without adding clutter.
grad('M 248 367 C 258 335 305 344 327 375 C 345 404 344 453 364 467 C 324 491 265 469 248 438 C 235 415 238 389 248 367 Z',(255,225,168),(255,237,197))
grad('M 378 372 C 402 342 450 341 468 372 C 486 403 469 443 441 460 C 415 477 388 484 364 467 C 381 436 366 402 378 372 Z',(255,225,168),(255,237,197))

# Wide-open eyes looking UP AND AWAY from the mug at lower right.
ellipse((251,310,347,415),'#965e35')
ellipse((254,311,345,410),'#fffbed')
ellipse((373,309,469,414),'#965e35')
ellipse((376,310,467,409),'#fffbed')
ellipse((263,321,309,377),'#a7b68a', '#59614c',2)
ellipse((385,320,431,376),'#a7b68a', '#59614c',2)
ellipse((271,322,301,368),'#273a31')
ellipse((393,321,423,367),'#273a31')
ellipse((274,326,285,338),'#ffffff')
ellipse((396,325,407,337),'#ffffff')
ellipse((289,351,294,357),'#d5e7c6')
ellipse((411,350,416,356),'#d5e7c6')
# Raised, softly curved brows: "Who, me?"
path('M 258 296 C 276 281 307 280 329 289',stroke='#a96932',width=5)
path('M 390 287 C 410 277 438 280 456 292',stroke='#a96932',width=5)
path('M 263 286 C 281 275 301 274 316 279',stroke='#ffdc96',width=3)
path('M 399 276 C 414 271 434 275 445 280',stroke='#ffdc96',width=3)
# Muzzle, little pink nose, and an almost-too-composed smile.
ellipse((296,406,365,466),'#fff0d1')
ellipse((354,405,424,465),'#fff0d1')
grad('M 343 416 C 349 411 366 411 373 416 C 370 423 364 428 359 429 C 353 427 347 423 343 416 Z',(211,136,114),(174,95,79))
path('M 359 429 L 359 441 C 352 450 342 449 337 444',stroke='#85553b',width=2.5)
path('M 359 441 C 365 448 375 449 381 443',stroke='#85553b',width=2.5)
for x,y in [(318,425),(327,432),(315,437),(397,424),(388,432),(401,436)]:
    ellipse((x-1.5,y-1.5,x+1.5,y+1.5),'#bf9464')
for spec in [
    'M 317 440 C 276 429 251 430 227 435',
    'M 316 451 C 278 448 254 455 236 463',
    'M 400 439 C 443 427 467 427 491 434',
    'M 401 450 C 438 447 461 453 480 461']:
    path(spec,stroke='#826043',width=1.5)

# A tipped porcelain mug, foreground right. Handle is behind the barrel.
soft_ellipse((721,826,962,877),(56,33,21),88,10)
handle='M 867 680 C 896 638 951 647 966 679 C 982 714 952 748 918 749 L 900 726 C 930 727 946 706 937 688 C 930 675 910 677 896 695 Z'
grad(handle,(255,252,231),(211,209,193),'#b7b9ac',2)
path('M 892 678 C 919 653 951 669 955 690',stroke='#fffdf1',width=6)
barrel='M 729 721 C 772 711 846 683 867 680 C 899 696 930 756 918 790 C 877 808 817 838 773 842 Z'
grad(barrel,(255,253,238),(213,215,200),'#a4aaa1',2)
path('M 757 729 C 794 720 841 701 864 695 C 884 707 900 736 906 757',stroke='#fffef4',width=9)
path('M 786 824 C 833 811 880 790 909 778',stroke='#bec5b9',width=4)
# The mouth faces the viewer, with clearly visible dark coffee inside.
grad('M 729 721 C 756 710 786 733 798 768 C 812 804 802 835 777 843 C 751 852 722 824 711 789 C 700 757 704 731 729 721 Z',(255,255,243),(215,218,206),'#aab0a4',2)
grad('M 732 735 C 750 729 773 750 783 778 C 792 804 786 824 774 829 C 756 835 736 813 726 788 C 716 763 717 741 732 735 Z',(122,111,91),(78,51,31))
path('M 727 777 C 742 767 762 781 781 784 C 791 808 784 824 774 829 C 755 832 737 814 727 789 Z','#5d3520')
path('M 726 776 C 742 772 762 783 780 783',stroke='#c49a62',width=3)
path('M 720 744 C 710 772 730 815 749 828',stroke='#fffdf0',width=4)
# Fresh stream and a single suspended drop beneath the lip.
path('M 770 823 C 768 836 775 838 779 841 C 783 845 785 850 781 853 C 772 854 767 843 765 836 Z','#654026')
path('M 780 859 C 778 864 775 866 777 870 C 779 873 784 873 785 870 C 786 866 782 862 780 859 Z','#5b321e')
ellipse((779,865,781,867),'#d0a570')

# Steam from the spill drifts into a tiny, suspiciously angelic halo.
steam='M 690 789 C 658 754 696 716 660 680 C 625 641 646 604 612 562 C 580 523 586 479 558 432 C 536 396 562 354 541 319 C 522 287 508 240 466 204 C 440 182 416 171 391 163'
soft_path(steam,(255,249,225),140,7,4)
soft_path(steam,(255,253,240),100,2,1)
soft_path('M 675 778 C 654 747 681 721 662 694',(255,249,225),100,3,2)
# Elliptical halo connects to the steam's last curl, not a separate icon.
soft_path('M 391 163 C 425 158 429 143 399 136 C 367 127 309 129 286 141 C 258 156 292 171 335 172 C 365 174 384 171 391 163',(255,249,219),180,6,4)
path('M 391 163 C 425 158 429 143 399 136 C 367 127 309 129 286 141 C 258 156 292 171 335 172 C 365 174 384 171 391 163',stroke='#d9bd76',width=4)
path('M 391 163 C 425 158 429 143 399 136 C 367 127 309 129 286 141 C 258 156 292 171 335 172 C 365 174 384 171 391 163',stroke='#fff8dc',width=2)

# Supersample resolve and strict entry contract.
im = im.resize((1024,1024), Image.Resampling.LANCZOS)
assert im.size == (1024,1024)
out = os.environ.get('MAKEFUN_OUTPUT_DIR','/output')
os.makedirs(out,exist_ok=True)
im.save(os.path.join(out,'entry.png'),format='PNG',optimize=True)
