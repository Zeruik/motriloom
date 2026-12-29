"""Rebuild the offline Kit from source."""
from pathlib import Path
from hashlib import sha256
import io
import json
import sys
from zipfile import ZipFile, ZipInfo

VERSION = '0.1.15rc2'


def pack(files):
    buf = io.BytesIO()
    with ZipFile(buf, 'w') as z:
        for n, data in sorted(files.items()):
            entry = ZipInfo(n)
            entry.create_system = 3
            entry.external_attr = (0o100755 if n.endswith('.sh') else 0o100644) << 16
            z.writestr(entry, data)
    return buf.getvalue()


def sha(v):
    return sha256(v).hexdigest()



root = Path(__file__).resolve().parent
core, kit = {}, {}
for name, expected in {'.gitattributes': '705fd4d6451a31d36b3df7de96f83f30ac976c9b4a6d1e51671d8e2f33e2d0da', 'Core/CPU-LINKS.md': '3744baf34bd52120aff8a559feeb9f7d049a3c0f27e3773eceb903888efc4726', 'Core/EXCHANGE.md': '56ac406b72d03f9456c80ee966401c6d8e288c97eca801834abac916cb3e7f2d', 'Core/FIRST-LESSON.md': '2a49d58265f48f4b0c9dd7c983c5427af997ea6755698f5f6ab94de88b064f44', 'Core/First-Lesson.html': 'd3c3db2d1c0abcdcb98d9a6a9aa0f1343ce8800632ad6c24e6060c4520adef8d', 'Core/LICENSE': '9f25638043bcaf48c55cc302bb552500e1c55e62d31922057ca4c7888d66a939', 'Core/MotriLoom.cmd': '1bb2d19c44dbbd45c92fd38d6ca7f83c0ea6d74433e3b198c716f41134e42d76', 'Core/MotriLoom.sh': 'fb8ebf5c908553c5c3eb531227e6b4e446131a9e30eb0c98458977014bf00aa1', 'Core/NOTICE.md': 'd50431f9f9dfa7482a2b67997eb2f0e10574b8a7ca050fc7cf49d677d88a33b0', 'Core/OFFLINE-RECEIVE.md': 'dc8323e1a8ef16e786c22ed6844ec396b3c90a34ce9a86e752fd201f9c4db3fa', 'Core/README.md': '537094ca45f1a8aa6380e907a9a1c62979a0fa5dafe2e908dbc1273d29503717', 'Core/RECEIVE-START.md': '537094ca45f1a8aa6380e907a9a1c62979a0fa5dafe2e908dbc1273d29503717', 'Core/Receive.cmd': '3b2b38e0c1fd125c89875f7ee55a0ce4fd6102c07f83210e6d1380e7bf59ea3d', 'Core/Receive.sh': 'cb673ba5aa57571ecbaf55e9315ed6158b7349d15fddd00a6ef75f61efdad86e', 'Core/SBOM.json': '735bf77683b5133779a4960bae56cde35a413c0d4a4c201d790772ddcae53b52', 'Core/START-HERE.txt': '537094ca45f1a8aa6380e907a9a1c62979a0fa5dafe2e908dbc1273d29503717', 'Core/Tray.mlplan': 'bbd1b227d48e269ec933bee7242eedba4893a5a6daff4d7b3e7a6ab0caca9c3c', 'Core/assets/motriloom.ico': '29b387b2d019888e6bc9876f23a888389a862468ae4dfb1fd397f174dbda1cd9', 'Core/assets/motriloom.png': 'bebe6847a49c625ee03b731966730538cc174e2638c3ecbbe89f88f7030b07f4', 'Core/core-files.json': 'fb50aee3da1bcefcaf2358bb98fb82ff30e012cbbf92645399f291f6b5ed00e4', 'Core/core.py': '99dc4b918f6ba89c16a0c44ebf130daadb586486d06b3ade7bfb64de1b6990e5', 'Core/lessons/LICENSE': 'dc840fb2e0b6d4112bdc093e29d3d26d67c1bea3dd7a19e0880130924987d8e9', 'Core/lessons/README.md': 'b50e9c300c06b4f900b9d2c8c78c17e644a849a4a86454ef3806d14dc260f29f', 'Core/lessons/cart/decisions.csv': '473b881c9066f831f3bcd355ea3134ead5fff3144a9e53b702cfa536c56cc090', 'Core/lessons/cart/manifest.json': '926bcade295760a824d544e4678322d1f80c662caa8ed3bbebcb8e78d7553884', 'Core/lessons/expired/decisions.csv': '4706bd197a991fc88601939d0d9032072293229dd79fb591d4b4dd3ca31aab48', 'Core/lessons/expired/manifest.json': '28ffbc39a5e09635431b78f217c83730f44839f05e0b7d945875bdc8326508e0', 'Core/locks/linux-core-cpu.json': '7367edb2e2e94db8623ce77964b644e583b0edd8165d91c0a95178d9f733ed45', 'Core/locks/linux-core-cpu.txt': 'db4a4260022fc265ae96b188276cc3026bda6896d740bec69d800ea5795c91e1', 'Core/locks/win-core-cpu.json': 'd9a76d258b02eead8a7491177cd3b84de440fda6c6bc03a7280f484d663adf44', 'Core/locks/win-core-cpu.txt': 'a91e8674358f5a1cabcd386db5808c01c2a93a23f95f05844d374ef86be461d6', 'Core/motriloom/__init__.py': 'e84ea3c0b97388234612395e3479c75fcbfc77cdb385b36bba92b91ea11fc8ae', 'Core/motriloom/align.py': '581afae360a517658ff5a40fa4aa9de7ba5d909312f8024202418b27b2f1de81', 'Core/motriloom/checklist.py': '820eef35baca77c471a1c0fd70ed700d52c7f995487624bbd8be8a994f5476d6', 'Core/motriloom/cli.py': '37c55bbc92640b6e68048af44aca058ddcc5379c0f50f33a95b16c115186e2c2', 'Core/motriloom/common.py': '8b6825474e4ec2397aa4ce31fafba07ac286cf65d5930e58f81633c6d6309a39', 'Core/motriloom/control.py': '49ae5add16058f376453bacb7f4e897687c7363770c8990946a5b47cf74b7fb9', 'Core/motriloom/core_local.py': '4a6fc39051786d8413e0ffbf6b7a5283defee4069e4bcbf763944e0cdaf13ad4', 'Core/motriloom/core_schema.py': 'e2dd812f095b58a374196de1abc7d372e26b748f8291cccf182a91fcc309dc7c', 'Core/motriloom/core_ui.py': 'b121f1cfc89f28c877af597f230457615f7abc354b239671a88a2f26737311c4', 'Core/motriloom/demo.py': '7492633a6854c523016548ab0e9c1640349e9422350684a57c5f20029390f3f2', 'Core/motriloom/exchange.py': '8b3d7e649ef21d71cddae85bc2ef58469869ee0de21c79e343b7c610c93fd15e', 'Core/motriloom/exchange_examples.py': '5aff38ac92fc02b42c4612c843430e6e1860110e2e748df911d63cb7eefe1028', 'Core/motriloom/exporting.py': '630fe088290da4efac1cbd26b6c451605a9fc6799c926fbaa053aa3fd33c8125', 'Core/motriloom/handoff.py': 'e5440b5bc7f5a2e89cec663ef53337a39a2985458e9d22b9ab6dadfbe6761642', 'Core/motriloom/kinet_exchange.py': 'b364362d776b4c530590b10685e448f5fe408b8fc42d9a236831181e406b62f5', 'Core/motriloom/lesson_review.py': '342e6463bf6b34edc144224203fe25b1c704269d75be7090cfc4ce7e71c69ae5', 'Core/motriloom/media.py': '68eb7831ca24f4afeff174a900d93e75c66a04ebfd00ebcbc99138024815bda3', 'Core/motriloom/metrics.py': '02f89d53b0bb4cb545968a05f4bd634d25ef27abbee8b63283838331c0aa243f', 'Core/motriloom/models.py': 'd9d47d041420366cdb6a73e42570bb89e0ab9074d92818afd204897f2f900156', 'Core/motriloom/plan_pass.py': '25ca172ac781bea8539a7f23f3d24e6a16888f2f40d005c97f1e526462aa85cd', 'Core/motriloom/project.py': 'c995c0f0b714acceeafa9db14bd814e62151a59ef019ac86751a298627fdcece', 'Core/motriloom/readiness.py': 'a2ef847c65c692d5b73a436f644619505d06260a6140f2bc091c22d980ef27f6', 'Core/motriloom/receive_ui.py': '833382479e5c9544e2157f355ac45c92adbd1e729332054d5afdc6eba35fe767', 'Core/motriloom/receiving.py': '00ac81b4ec9abc80e0124606662f6340a35b170b9c160a89c162696fa1ec97f2', 'Core/motriloom/registry.py': '11a0ca04f825a8dcf5453e3f6032fac0bc9628414a313d6c4789147d30719a57', 'Core/motriloom/report.py': '3e44c874454abc30aa2842b9ea7167e6a7f8317378a4aad21ac86217a2738657', 'Core/motriloom/tables.py': '711912086b76caa64114e6e3386e868a2a33c0f3b777ba75c1e46a272bbd9828', 'Core/motriloom/training.py': '297a69fff0515b7a2cf6def24da93bd93127fbaa48dfb6f826af11bb05dd4c96', 'Core/motriloom/welcome.py': 'feeb667e94f4fc6d2545546ed1f2fd6b1c22126ad1ae19c7f94823a580bf5c54', 'Core/motriloom/windows.py': '88a54c8eeec9ee83216f0c6340f7105a94b4a7dbf0c66800bc8bdbd78d2a36ae', 'Core/schemas/adapters.schema.json': '5893cb1820095b21b08560b9cf84ad06b1dd6bf9acea3c80481ce1d794f690c4', 'Core/schemas/model.schema.json': 'f4361a20a8b091572ed9ba4bbc530029d994ee286475efa600556fe09fdd6f72', 'Core/schemas/project.schema.json': '7ec3f50d8940c55103df857e14a85cd1bc4d9bd63442fd43c8db4c6180e28b1b', 'Core/schemas/run.schema.json': 'e7395a9da38ec33dfdb1a617baceea6eebf06295cced89f2e620737cf0bedcd7', 'LICENSE': '9f25638043bcaf48c55cc302bb552500e1c55e62d31922057ca4c7888d66a939', 'README.md': 'e9ff6384e079aa56704da8ff90686cb3b4ff30889bf38b604e15008d9dfeabbf', 'Templates/LICENSE.in': '9f25638043bcaf48c55cc302bb552500e1c55e62d31922057ca4c7888d66a939', 'Templates/NOTICE.md.in': 'd50431f9f9dfa7482a2b67997eb2f0e10574b8a7ca050fc7cf49d677d88a33b0', 'Templates/RECEIVE-START.md.in': '537094ca45f1a8aa6380e907a9a1c62979a0fa5dafe2e908dbc1273d29503717', 'Templates/SBOM.json.in': '8e543f1aaeeecdc906b1988f07a1182729c64881c501415fcba6b65fc39083b1', 'Templates/SHA256SUMS.in': '83f8e6ad137cf2e24ee7dd3e9f54c688b0453d53a416f15f219d8e6eccdd45f5', 'Templates/START.html.in': 'ae7a816ecf8eb7b45b117106cf8c27fd62e8ec4edfda8ca6db02dc06b94ba1b4', 'Templates/Setup.cmd.in': '162d2725453ec89aa2286b8c6258d3427c74201908829c6c27b4f92c31defc44', 'Templates/Setup.sh.in': '4276d673013ea9d8daabbf5c5e99e181ad374ed8d0b2a25ebf425726973e5351', 'Templates/Starter.py.in': '8f4388dd43ce5e8db4a7dd0bd518c98821ee1a59d5e7f69a583d1a71db62bf1f'}.items():
    path = root / name
    if any(p.is_symlink() or p.is_junction() for p in [path]+[root/q for q in Path(name).parents]):
        raise ValueError(name)
    data = path.read_bytes()
    if sha(data) != expected:
        raise ValueError(name)
    if name.startswith('Core/'):
        core[name[5:]] = data
    elif name.startswith('Templates/'):
        kit[name[10:-3]] = data
kit['Core.zip'] = pack(core)
result = pack(kit)
if sha(result) != '0264014e514b7f474aa6260180f14944fc2710a37dcb4b567c3d1b2e49c0de70':
    raise ValueError('Kit mismatch')
with (root/'Kit.zip').open('xb') as f:
    f.write(result)
print(sha(result))
