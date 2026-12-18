import {strict as assert} from 'node:assert'
import {test} from 'node:test'
import {blackglassShutdownWitness} from './blackglass_shutdown_watch.mjs'
test('a log stall is not an actual HotSpot thread dump',()=>{
 assert.deepEqual(blackglassShutdownWitness(['[server]: Saving worlds','"Server thread"']),
                  {verifiedHotSpotDump:false,threads:[]})
})
test('snippets are limited to known shutdown-related thread names and Java frame identifiers',()=>{
 const d=blackglassShutdownWitness(['Full thread dump OpenJDK 64-Bit Server VM',
  '"Server thread" daem0n','   java.lang.Thread.State: WAITING (parking)',
  '        at java.util.concurrent.CompletableFuture.join(CompletableFuture.java:14)',
  '        at aqb$$Lambda/0x0000abcd.execute(Unknown Source)','        unrelated path/user/secret.log','"some-unscoped-thread" another argument',
  '        at org.ignored.value(value.java:92)','"IO-Worker-1" daemon',
  '   java.lang.Thread.State: RUNNABLE','        at java.base/java.io.FileOutputStream.writeBytes(Native Method)'])
 assert.deepEqual(d,{verifiedHotSpotDump:true,threads:[
   {thread:'Server thread',state:'WAITING',topJavaFrames:['java.util.concurrent.CompletableFuture.join','aqb$$Lambda.execute']},
   {thread:'IO-Worker-1',state:'RUNNABLE',topJavaFrames:['java.io.FileOutputStream.writeBytes']}]})
})
