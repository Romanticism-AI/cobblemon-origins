"""Exact stock client model codec only; no GPU/client startup."""
from argparse import ArgumentParser
from hashlib import sha256,sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import os,subprocess
from verify_with_minecraft import SERVER_SHA256,JAR_PATH

CLIENT='30c73b1c5da787909b2f73340419fdf13b9def88'
MODELS={'6e33c0fb899ab71b1ba8b85d435430f7695bc32e6e88e178fe5cfc24c23104b2':18,
        '0cd4204ee60300ca8a505d8f491079875676935285b7f919ccfd3572a665022e':18,
        'ea995974f54d148b2b5765cb22dfca730e10bf2e560c1ec20d74fc827d83102d':18,
        'f28df6f1fb967e1ce6cb22b16ec2128fdf83c96e259cd29d9e0341383f0d9320':18,
        '8c6100ba65f8f292503695a1e655ad9d798005a1fe721a43d42aa4347df3000a':20,
        'a5e330d5e1a65045330867c135f5dad18831268f53acc028a37399d7b897f3fb':10,
        'f1b433da3bf70ecd5de8f578d18f8b0fc9ad17ff9d29efa0be785c0f89152313':10,
        '81ff57abbc831a935eb6af09c5d64d421c5abd6de5a55b6f93716eb633c0b4b6':20,
        '605f2c8438d8cd2266110b16e82a12fe291a7615c3ad2739794a7a6d85ad5241':20,
        '9f18b0b868a67ab11df96a4a133914dd75277e594043bcdf8f9730e3dc94274a':20,
        '77b17f522f5cd633431dce65fd17e7fe861b59e96c913b9bc708ebbd75901c52':20,
        'f9d8a7c6e4e32a79c964c260598cd0011dc3e9f6f23270a3e19839b1ccecc802':20,
        'b7130636c0160303d03286dab25031d336b5094cba44b66d5d075b3f245fac59':22,
        'de439c53a182c80dc41f6601c7eeb129f1f6efe9e5a1f5c515522b731cf74229':18,
        'c150550e840276126f4b78672fc1d58dc555390b1be377b467df7c40c058d2e6':20,
        'ecca3fca0d9eefac8c31af33e8bf0544e65ac016eda0619ff561f2569ecf7c21':20,
        'c611ccf3a80db267f67d7e6e7bf364d5611dde0a4394a9ad92b99fd7661b547c':20,
        '04fabe251816aa8575c5e9e8a6998d1b9ca3400511f5208c2df811a37c02d5a5':20,
        '164ae4f841c3733628f1ad3dc2b231203af5beca22e887470754075d97b4ec7d':21,
        '28f239eaccfc949c191e4c201e621ae63fcacbf81c69e6f6a8ffadc56b381dc6':20,
        'd5db24f05623162170eece11a6f79ae5e8fb23d445d1711a493445cf87b9d779':20,
        'bd94213399b8ec424bccd2057729e21d8d4fdb0c3c5ce7566bbe4b70f39756a8':20,
        '665a63b1c521c248064fcd1b582de027f192556afbd7d7e4f348c86f3439f0d8':20,
        '02dcffafdf522662702a67227487839075db7f0d80d6e107d4b9f1229471250b':20,
        '14c73e7256025e40e51098e5186105c00623d01b5e6f11e2bc80ec0bc45fe0e1':20,
        '87111001a85166bf549a88ba32d8d3513e06ea2599c12dc5a8ffcc45ffe83b72':20,
        '784bdf2d054070b33b4da33570406a5412bdaa6ccdfa8f317c14314f047860a6':18,
        'a167941137daa6ed4639c5b3c39f53c0db90af51637a136a093193bcb78e4f50':20,
        'e0e81ecdfe316faddd58dfd98c2a95cdcd32f683a1a145dd2bf3ecf16ef32265':20,
        'ed779a0cec210fe06ffe328287963baae5197430c6486e68c92a6d328d1d9315':22,
        '18f69d60152b3cfb4b6ce140778f0bf8e0afb1ad07b90362e3838c4023404b23':22,
        'fa0228a625d8f2a57f9a6b151f2e7c5d1051581f8e7311b21b5bd314e93bfc0d':11,
        'a83a73e67e85ba6c86889a8d455f4fd626edcc447ba425558f44097a90e0e3aa':11,
        '508cfbdbf1df7ae54502157a097cc876f0cb66670d963313f1728f30a40c58db':22,
        '13bde41e1b71740c8c43c635e0ff710818cd0804371c8a3c6b1359aeb835ec88':25,
        '00a353ede084939605fa9405b13fadd2cad379dda84e9c3834d63761e3c7a939':24,
        'a278155d8fe6872e892ad0df4c342948031f7e0b706227fcf9f029f287eddf0d':22,
        '54ecf2b9ad6d28160d369c2d94f09652d321b14fecd8519a3b9032ad1841515c':22,
        '3ceb557c5dddd470eb922d0b7aabe4507521f81919b514d4426baf7dcda99130':21,
        '908f720c1d14cfd5cfe509be0ff3266d7a6dba80b96e5c2fcce8aed16510cd92':25,
        '4fa204130a83957f63885c4213f7f320f3bb2d7878c6d98e1392f6e78dacd0db':20,
        '94e28df6dab22b34bc90710e9c7ce350dec7faca85f86d981961868290609658':20,
        '479e4ec3a0298c47451ad6274e00d5cd254df5dfbbe05d0cc4e95f55742743d1':20,
        'ffcc3528378db9886f4c822c915ff6bcaac4019fc6f2800555b977d5f9ec642a':20,
        '9e4507d1c1cddb71ea4f7b72c81e01c9574e7ac1ff84acba3599d3205d6452d4':12,
        'af0275d43b8a47137479e8a0bf71eb194652945ca0f3b534f3f966bda08f5bfe':12,
        'f87b2e7d034fbf3b37bdf662560d0f235ccbef0331b1e71ab84e2760843a89ed':24,
        '1b883fe419ea36cf29ad2e46f95bfaa1a560f710436add5bdce9ec991f690f22':14,
        '71f0ed3d2c00241e571f409c77b7794b167955d6dd04111f16591fee3d5d442e':14,
        'bd33118583ecdc90e0991170c8a50b937c8c3ed5f720b32f2e1ba39079ee66bd':28,
        '6e999553c5f645801f770437e1273c3efc74e1567cad1f3f229e0945e614d698':25,
        'fc0aac4244a3048eb3b312504c8dae9fd43df96e5f26f15e37ff9469e0ffee8c':25,
        'b80a7fd3841039e0024d3a5b833b06b642b36643db2a30ecf64a018a84171f7e':25,
        'c4d34d053fb06510aa93e49d00a4107cb41e8f9d67fccf47d75ca9cfd946a79b':21,
        'd293d7a55360e06d2ed0eec05d8de4944becdeff80a6f489c9bb8f90a9362b63':25,
        '16f1ccc50db2e993f2f9f59db4e7e48a56a034849b821a702fd4f88798e4f464':22,
        '34cb6c8922fa5a30ed5abd77c54d2c9182cc17f2b5524afd5e636fe31bd7894d':37,
        'a0843b8cf29abe00a5df69fc16451c4c36b6ff904123a39eb7ff855930b989ef':30,
        'e80fc3a088c3b780542686a85d416c8eeeb9d56a6211f19a17e4a4d875974549':20,
        'e92abe35100ab9387594bb19a34e2c9c0aa4e70e822c05b635eebc0a12e5876b':41,
        'ce714a19fd657b8e32ae35a754b9b3acdec8c31acf83a3041c6715bfd09c87b1':52,
        '6aa59ca2ad8a71cb922ceb1dfd1f0fa841a315a20fdc83926e2ebcf9408b8dd3':52,
        'e2766a5de126d922a8c695aa8a0f12cef5d05d43b02d0a48376dff52f8b002fb':18,
        'dcebb1c236618f6c7cfd578cefac7dcad1fdc241c5e60b0012195f48cdd98edd':18,
        '71e1aa6f605cd712478588274f692d713703c0b698bc66911d174ddaf6f6502a':12,
        '66abf2b91e900cade3fdaf3209ef4e6230fe816c10cb34ffd3efe11a6dda21a2':24,
        'b1494ccf1579e7056819213833f5df0de148da4e83ddae1b68f28854fd0d37cb':12,
        '3461ee12c97230c4be4b66e24fb528911dc82effdddfaa4fe20afd9cc05f6f4c':18,
        '6812257434a9d677077003f158470259dddd6e63c648eee3130704842a68665b':18,
        '7eab25fca225fb070d9eb3a696a59dc706ec091c037b7f2983991ca77a11f072':18,
        'd4d9b3aed4173a4b8c636b291f4fd118ac46ebe853191c33a69e5c9ae8723363':20,
        '1a74444f02e6c42a666a076d50785df0a6fe9da818a7c82ce0d8baf71392a5e4':18,
        '77b9a3fcabd50166e3164d8dfe2912cdd4ff5f47f4357c4e9021d810f41f8240':18,
        'a2b2c445547ed464ec4d6db57ae7d697798f356a3c7d6713cdf9e6fc41ea2c0e':22,
        'ad302d4e9d1b26544998d60608fd695ae697012ea86d157edbed5053e275aa24':29,
        'f202511cc2f2cbf5e6a3fcd29cd09d0a63374af65de2e128c3cf0b19500ed77c':22,
        '228836f200632e47ce2befed918707d96ed5405ed71b123ec8266f63f9084efd':31,
        'a6c26469f9e02e97267bc90e438ccbfefb84531d83cea464d99fc3680715796c':28,
        '6a68b3be4a023764d3ec1a043c10b10a6df4e13207ca7b4c7c8107d636c278f2':24,
        'c3825393b2f12c90a457631f43511e4b29c42b2b8e5ea11d8f2cc1b63304f321':23,
        '5a3785c6938e2426ee5ff58db72f222aace8f5e26602c2102dadd3a2298a197d':21,
        '3b91e84214c11630265f8fe93839e81b9e7d6e1b747d6520b39cd0704e72bc1a':12,
        'fe6434e829a2364773d7c3b02eefe4720d877cf9eabcdb33e5b4d1ee642f8d4a':24,
        '046b14da5b24569b48b4ff1dc0e057ae65f44235a5cb52ced4f8fe39e3894c69':12,
        'a7e9c0b4d124ed3611b3ca3b0cc62d7a053c731c82969cfdd4075815085c9842':20,
        'f6b021997a26b2b561b7b9572897456da18ca92626ff2116a433fa23a46f8643':28}

def verify(model,client,server,java='java'):
    count=MODELS.get(sha256(model.read_bytes()).hexdigest())
    if count is None:raise ValueError('Exact reviewed signature model required')
    if sha1(client.read_bytes()).hexdigest()!=CLIENT or sha256(server.read_bytes()).hexdigest()!=SERVER_SHA256:
        raise ValueError('exact official client and server library bundle required')
    if os.sep in java:java=os.fspath(Path(java).resolve(strict=True))
    with TemporaryDirectory(prefix='origins-client-model-codec-') as tmp:
        root=Path(tmp)
        with ZipFile(server) as z:
            cp=[z.extract(n,root) for n in z.namelist() if JAR_PATH.fullmatch(n) and n.startswith('META-INF/libraries/')]
        cp.insert(0,str(client.resolve()))
        source=Path(__file__).resolve().with_name('VanillaItemModelAudit.java')
        subprocess.run([java,'-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-Xlint:all','-Werror','-proc:none',
            '-cp',os.pathsep.join(cp),'-d',str(root),str(source)],cwd=root,check=True,timeout=60)
        subprocess.run([java,'-Xmx512m','-cp',os.pathsep.join([str(root),*cp]),'origins.qa.VanillaItemModelAudit',str(model.resolve()),str(count)],
                       cwd=root,check=True,timeout=60)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('model','client','server'):p.add_argument(n,type=Path)
    p.add_argument('--java',default='java');a=p.parse_args();verify(a.model,a.client,a.server,a.java)
