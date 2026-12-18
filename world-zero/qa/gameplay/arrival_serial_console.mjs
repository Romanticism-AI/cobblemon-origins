/** One in-flight native console query. The response stream does not label
 * all keys (notably /data get entity), so replies cannot be multiplexed.
 * A failed/timed-out query poisons the queue; no late reply can witness a
 * later command. Independent passive event reads and cleanup use no query.
 */
export function serialConsole({logIndex,send,observe}) {
  let pending=Promise.resolve(), previousFailure
  return (command,match,label,ms)=>{
    const result=pending.then(async()=>{
      if(previousFailure) throw Error('not sent after uncorrelated console query: '+label,{cause:previousFailure})
      const start=logIndex()
      send(command)
      return observe(start,match,label,ms)
    })
    pending=result.then(()=>{},error=>{previousFailure??=error})
    return result
  }
}
