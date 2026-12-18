// Only bounded, private HotSpot frame categories. Never report arbitrary log lines.
export function blackglassShutdownWitness(lines) {
 const marker=lines.findIndex(line=>/^Full thread dump (?:OpenJDK|Java HotSpot)/.test(line.trim()))
 if(marker<0)return {verifiedHotSpotDump:false,threads:[]}
 const threads=[];let current=null
 for(const raw of lines.slice(marker+1)) {
   const entry=raw.match(/^"([^"]{1,100})"/)
   if(entry) {
     const name=entry[1]
     current=(name==='Server thread'||threads.length<10)&&/^(?:Server thread|IO-Worker-\d+|Worker-Main-\d+|Chunk (?:I\/O|Worker)[\w -]*)$/.test(name)
       ?{thread:name,state:null,topJavaFrames:[]}:null
     if(current)threads.push(current)
   } else if(current) {
     const state=raw.match(/^\s+java\.lang\.Thread\.State: (\w+)/)
     if(state)current.state=state[1]
     const frame=raw.match(/^\s+at (?:[a-zA-Z0-9._$@-]+\/)?([a-zA-Z0-9._$<>]+)\(/)
     if(frame&&current.topJavaFrames.length<6)current.topJavaFrames.push(frame[1])
   }
 }
 return {verifiedHotSpotDump:true,threads:[...threads.filter(t=>t.thread==='Server thread'),
   ...threads.filter(t=>t.thread!=='Server thread')].slice(0,6)}
}
