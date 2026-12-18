import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { closeSync, fsyncSync, linkSync, mkdirSync, openSync, readFileSync,
  readlinkSync, realpathSync, unlinkSync, writeFileSync } from 'node:fs'
import { basename, dirname, join } from 'node:path'

export const JOURNAL='Residual-Fitting-V2-Progress'
const SHA=b=>createHash('sha256').update(b).digest('hex')

function syncDir(dir) {
  const fd=openSync(dir,'r')
  try { fsyncSync(fd) } finally { closeSync(fd) }
}

export function commitJson(path, body) {
  const payload=Buffer.from(JSON.stringify(body,null,2)+'\n')
  const temp=path+'.private-pending'
  const fd=openSync(temp,'wx',0o600)
  try { writeFileSync(fd,payload); fsyncSync(fd) } finally { closeSync(fd) }
  linkSync(temp,path) // atomic create-new, cannot replace prior evidence
  syncDir(dirname(path))
  unlinkSync(temp)
  syncDir(dirname(path))
  return SHA(payload)
}

export function observedJava(pid,workdir) {
  if(!Number.isSafeInteger(pid)||pid<1||process.platform!=='linux') return null
  try {
    const root='/proc/'+pid
    const stat=readFileSync(root+'/stat','utf8')
    const ticks=stat.slice(stat.lastIndexOf(')')+1).trim().split(/ +/)[19]
    const second=readFileSync(root+'/stat','utf8')
    const secondTicks=second.slice(second.lastIndexOf(')')+1).trim().split(/ +/)[19]
    const cwd=readlinkSync(root+'/cwd')
    const args=readFileSync(root+'/cmdline')
    const parts=args.toString().split('\0')
    const jar=parts.indexOf('-jar')
    if(!/^[0-9]+$/.test(ticks)||ticks!==secondTicks||cwd!==realpathSync(workdir)||
      basename(readlinkSync(root+'/exe'))!=='java'||jar<1||parts[jar+1]!=='server.jar') return null
    return {pid,bootId:readFileSync('/proc/sys/kernel/random/boot_id','utf8').trim(),processStartClockTicks:ticks,
      commandSha256:SHA(args),exactFixtureCwd:true}
  } catch { return null }
}

export function openResidualProgress(root,source) {
  const dir=join(root,JOURNAL)
  mkdirSync(dir,{mode:0o700}) // Fresh only. A complete/partial V1 or V2 cannot resume.
  syncDir(root)
  const epoch=process.hrtime.bigint()
  let previous=null,seq=0,lastNativeTick=-1
  return function progress(phase,stat={},nativeTick=null) {
    assert.match(phase,/^[a-z0-9-]{2,64}$/)
    assert.ok(nativeTick===null||(Number.isSafeInteger(nativeTick)&&nativeTick>=lastNativeTick&&nativeTick>=0),
      'never infer a native timestamp or use a stale one')
    const n=seq+1
    assert.ok(n<=96,'bounded journal')
    const packet={schema:'origins/private-residual-progress/2',archiveSha256:source,sequence:n,
      recordedUtc:new Date().toISOString(),monotonicElapsedMs:Number((process.hrtime.bigint()-epoch)/1000000n),
      nativeTick,phase,previousRecordSha256:previous,observed:stat,
      liveFullPassNotImplied:phase!=='terminal-native-result'||stat.passes!==true}
    previous=commitJson(join(dir,String(n).padStart(3,'0')+'-'+phase+'.json'),packet)
    seq=n
    if(nativeTick!==null) lastNativeTick=nativeTick
    return previous
  }
}
