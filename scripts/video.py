"""Local, no-network entry point. Approval commands only record real user decisions."""
import argparse, json, sys, subprocess, os
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from common import tool, probe, check, num, data
import project as pr
from delivery import pack,locate,compare
from review import review,tighten,pauses


def parser():
    cli=argparse.ArgumentParser(description='视频工作流 · 以秒为单位，所有输出写入新文件')
    subs=cli.add_subparsers(dest='cmd',required=True)
    def sub(name,help,project=True):
        s=subs.add_parser(name,help=help,description=help)
        if project:s.add_argument('project',type=P,help='项目根目录')
        return s
    sub('doctor','检查工具路径，不联网，不生成语音',False)
    s=sub('probe','检查媒体参数',False);s.add_argument('media',type=P,nargs='+')
    s=sub('init','创建项目管理目录与题材模板');s.add_argument('--title',required=True)
    s.add_argument('--kind',choices=['tutorial','explain','interview','ambient','other'],default='explain')
    s.add_argument('--size',type=int,nargs=2,default=[1920,1080]);s.add_argument('--fps',type=float)
    s.add_argument('--target',type=float,default=120);s.add_argument('--platform',default='平台待定')
    s.add_argument('--source',action='append',default=[])
    sub('status','读取当前版本和下一步')
    s=sub('approve','只记录用户对实际交付稿件的明确回复，不推断同意')
    s.add_argument('stage',choices=['direction','script','sample','final']);s.add_argument('--note',required=True,help='用户确认原话')
    s=sub('build','使用 input 和 plan.json 创建下一版可编辑工程')
    s.add_argument('--extend',action='store_true',help='通过样片后，在样片前后增加镜头并验证原样片段')
    s=sub('render','用 OpenFilm 导出样片或全片并自动质检，返修片段截取自新版全片')
    s.add_argument('kind',choices=['sample','full','excerpt']);s.add_argument('--start',type=float);s.add_argument('--end',type=float)
    s.add_argument('--workers',type=int,default=3);s.add_argument('--loudness',type=float,help='可选的 OpenFilm 导出 LUFS 目标')
    s=sub('revise','先登记返修区间，再修改新方案。改文案、配音或整体风格加 --major')
    s.add_argument('--start',type=float,required=True);s.add_argument('--end',type=float,required=True)
    s.add_argument('--reason',required=True);mode=s.add_mutually_exclusive_group();mode.add_argument('--major',action='store_true')
    mode.add_argument('--timing',help='仅缩短停顿，给出 input 下 tighten 生成的 .map.json 文件名')
    s=sub('pack','制作验收交付目录，不发布、不上传');group=s.add_mutually_exclusive_group()
    group.add_argument('--cover',type=P);group.add_argument('--frame',type=float)
    s=sub('locate','根据字幕或时间定位到镜头和素材源时间',False);s.add_argument('--index',type=P);s.add_argument('--sub',type=P)
    s.add_argument('--at');s.add_argument('--query')
    s=sub('compare','比对修改区间之外的画面及全片声音',False);s.add_argument('old',type=P);s.add_argument('new',type=P)
    s.add_argument('--start',type=float,required=True);s.add_argument('--end',type=float,required=True)
    s=sub('pauses','检测 -40 dB 以下低音量段',False);s.add_argument('media',type=P);s.add_argument('--min',type=float,default=.5)
    s=sub('tighten','只删除已核实的干声停顿，保留时间映射',False);s.add_argument('voice',type=P);s.add_argument('out',type=P)
    s.add_argument('--cut',nargs=2,type=float,action='append',required=True);s.add_argument('--sub',type=P)
    s=sub('check','对任意已有视频做本地检查并保存到新目录',False);s.add_argument('media',type=P);s.add_argument('folder',type=P)
    for name in ('sub','voice','script','expected'):s.add_argument('--'+name,type=P)
    return cli


def main(args):
    c=args.cmd
    if c=='doctor':
        tools={name:tool(name,False) for name in ('ffmpeg','ffprobe','openfilm')}
        adu=P(os.getenv('CODEX_HOME') or P.home()/'.codex')/'skills/adu-motion-video/SKILL.md'
        return dict(python=sys.version.split()[0],tools=tools,missing=[k for k,x in tools.items() if not x],
                    adu=str(adu) if adu.is_file() else None,scope='仅检测路径，不确认运行时、账户、配音服务或素材许可。')
    if c=='probe':return {str(f):probe(f) for f in args.media}
    if c=='locate':return locate(args.index,args.sub,args.at,args.query)
    if c=='compare':return compare(args.old,args.new,args.start,args.end)
    if c=='pauses':return dict(seconds=pauses(args.media,num(args.min,.02)))
    if c=='tighten':return tighten(args.voice,args.out,args.cut,args.sub)
    if c=='check':return review(args.media,args.folder,args.sub,data(args.expected) if args.expected else None,args.script,args.voice)
    p=args.project.resolve()
    if c=='init':return pr.init(p,args.title,args.kind,args.size,args.fps,args.target,args.source,args.platform)
    state=pr.load(p)
    if c=='status':return pr.status(p,state)
    if c=='approve':return pr.approve(p,state,args.stage,args.note)
    if c=='build':return pr.compile_version(p,state,args.extend)
    if c=='render':
        check(args.kind=='sample' or args.start is None and args.end is None,'仅样片允许指定起止，返修片段使用登记区间')
        return pr.render(p,state,args.kind,args.start,args.end,args.workers,args.loudness)
    if c=='revise':return pr.revise(p,state,args.start,args.end,args.reason,args.major,args.timing)
    if c=='pack':return pack(p,state,args.cover,args.frame)

if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
    try:
        result=main(parser().parse_args())
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        if isinstance(result,dict) and result.get('errors'):sys.exit(2)
    except (ValueError,KeyError,OSError,TypeError,IndexError,subprocess.SubprocessError) as exc:
        print('无法继续　'+str(exc),file=sys.stderr);sys.exit(2)
