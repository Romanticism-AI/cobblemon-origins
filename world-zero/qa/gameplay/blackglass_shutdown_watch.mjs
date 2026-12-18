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
     // HotSpot may append a per-process address to a generated lambda name.
     const symbol=raw.match(/^\s+at ([^()\s]+)\(/)?.[1]?.replace(/\/0x[0-9a-f]+(?=\.)/i,'')
       .replace(/^[a-zA-Z0-9._$@-]+\//,'')
     if(symbol&&/^[a-zA-Z_$][a-zA-Z0-9._$<>]*$/.test(symbol)&&current.topJavaFrames.length<6)
       current.topJavaFrames.push(symbol)
   }
 }
 return {verifiedHotSpotDump:true,threads:[...threads.filter(t=>t.thread==='Server thread'),
   ...threads.filter(t=>t.thread!=='Server thread')].slice(0,6)}
}
