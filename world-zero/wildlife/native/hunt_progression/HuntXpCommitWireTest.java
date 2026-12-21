package origins.huntxp;
final class HuntXpCommitWireTest{
    public static void main(String[] ignored)throws Exception{
        byte[] key=new byte[32];for(int i=0;i<key.length;i++)key[i]=(byte)i;
        var p=HuntXpNativeSaveTest.mark(10,1,4,3,0,"EARNED");
        var payload=HuntXpCommitWire.payload(p,"a".repeat(64));
        if(!HuntXpCommitWire.mac(payload,key).equals("a01f3ec01eab8a2e3147de4ea66eb46c4f72c9955842f40ff4c3c6279b621de4"))throw new AssertionError("cross-language golden");
        if(HuntXpCommitWire.sign(null,null,key)!=null)throw new AssertionError("opaque proof missing");
        try{HuntXpCommitWire.mac(payload,new byte[32]);throw new AssertionError("default key");}catch(IllegalArgumentException expected){}
        System.out.println("PASS 3 exact native HMAC wire/opaque mirror/default-key cases");
    }
}
