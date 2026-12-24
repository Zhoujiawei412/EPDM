"""在独立副本运行，记录逐步命令、退出状态与输出。"""
from pathlib import Path
import os,sys,shutil,datetime,subprocess,json
R=Path(__file__).resolve().parent
base=R/'02_实验工程'
stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
dest=R/'04_复现记录'/stamp
root=dest/'EPDM库'/'库'
py=sys.executable
env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
for k in ['OPENAI_API_KEY','EPDM_API_KEY']:env.pop(k,None)
deps=R.parent/'EPDM库/库/taskF5/.deps'
if deps.exists():env['PYTHONPATH']=str(deps)+os.pathsep+env.get('PYTHONPATH','')
node=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
if node.exists():env['NODE_PATH']=str(node)
env['MPLCONFIGDIR']=str(dest/'.mpl')
plan={'基础':('.',['-m unittest discover -s tests','-m research.run']),
'A':('evidenceA',['check.py']),
'B':('taskB',['audit.py','b3.py']),
'C':('taskC',['node audit.cjs']),
'D':('taskF5',['compat.py']),
'E':('taskE',['audit.py','reference.py','run.py','score.py']),
'F1':('taskF',['language.py','guard.py','simulation.py','exact.py','audit.py']),
'F2':('taskF2',['language_check.py','evidence.py','clusters.py','regression.py','audit.py']),
'F3':('taskF3',['evaluate.py','candidate.py','sim.py','ablate.py','audit.py']),
'F4':('taskF4',['score.py','review.py','policy.py','accessory.py','board.py','node test.cjs','audit.py']),
'F5':('taskF5',['physics.py','build.py','node test.cjs PY','measure.py']),
'绘图':('taskF5/论文原图',['绘图.py']),
'检索':('.',['node TEST PY']),
'重建':('evidenceA',['build.py','check.py','batch2/build.py','../taskB/b3.py','../taskC/build.py'])}
if __name__=='__main__':
 todo=sys.argv[1:] or ['检索','F5']
 if todo==['全部']:todo=list(plan)
 if not set(todo)<=set(plan):raise SystemExit('可选阶段 '+str(list(plan)))
 dest.mkdir(parents=True)
 print(dest,flush=True)
 if todo==['绘图']:shutil.copytree(base/'EPDM库/库/taskF5/论文原图',root/'taskF5/论文原图')
 else:shutil.copytree(base,dest,dirs_exist_ok=True)
 records=[]
 for stage in todo:
    folder,steps=plan[stage]
    for step in steps:
        args=step.split()
        if args[0]!='node':args.insert(0,py)
        args=[py if s=='PY' else str(R/'检索验收.cjs') if s=='TEST' else s for s in args]
        print(stage,step,flush=True)
        with (dest/'运行日志.txt').open('a',encoding='utf8') as stream:
            stream.write('\n'+stage+' / '+step+'\n');stream.flush()
            cwd=root/folder
            if stage=='重建':
                target=(cwd/step).resolve();cwd=target.parent;args[-1]=target.name
            p=subprocess.run(args,env=env,cwd=cwd,stdout=stream,stderr=subprocess.STDOUT)
        records.append([stage,folder,step,p.returncode])
        (dest/'状态.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),encoding='utf8')
        if p.returncode:print('失败',stage,step,flush=True);break
 sys.exit(int(any(t[-1] for t in records)))

