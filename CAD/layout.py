import re, json, sys
from pathlib import Path

def parse(path):
    stack = [[]]
    for token in re.findall(r'"(?:[^"\\]|\\.)*"|[^\s()"]+|[()]', Path(path).read_text()):
        if token == '(':
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(token.strip('"'))
    return stack[0][0]

def nodes(item, tag):
    return [x for x in item if isinstance(x,list) and x[0] == tag]

def val(item, tag):
    return nodes(item,tag)[0][1:]

if __name__ == '__main__':
    board = parse(sys.argv[1])
    print('Board outline:', [item for item in nodes(board,'gr_rect') if val(item,'layer')==['Edge.Cuts']])
    for f in nodes(board,'footprint'):
        ref = next(q[2] for q in nodes(f,'property') if q[1]=='Reference')
        print(ref, f[1], val(f,'at'))
        if ref in ['DS1','U1','U2','SW13','SW14']:
            for item in f:
                if isinstance(item,list) and (item[0]=='pad' and (item[1] in ['', '1','2','20','4','7','8','14','MP'] or ref in ['SW13','SW14']) or item[0].startswith('fp_') and nodes(item,'layer') and val(item,'layer')[0] in ('F.Fab','F.CrtYd')):
                    print(' ',item[0:3], *(a for a in item[3:] if isinstance(a,list) and a[0] in ['layer','end','at','drill','center','size']))
