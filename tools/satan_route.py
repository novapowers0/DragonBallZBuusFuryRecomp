"""Verify the campaign checkpoints from the first rescue through the World Tournament."""
import argparse
import json
from pathlib import Path
from check_release import ROOT, require
from replay_route import run as replay, digest, trace

ROUTES = ROOT/'tools/routes'
HERO = 'e0fb5867cabb671de32d67aee7c279872ccb8fb7d7150f29610a73ac88bd1413'
SCHOOL = '41796e8990e4406e1112dd02eeb9bd50f78465bc8397d08f36c5e29654d85ab8'
STAGES = (
    ('hero','load-slot-one',1050,'4e7b85af83f7ddff0a0b412f7f94274d355c3b72a03a181dd2b7f41a1bf4950b'),
    ('mission','satan-school-spain',8432,'616d870600d2c3aa7c9ca0c3f17485364379df1e2f9159a1b61504658745095b'),
    ('restart','load-slot-one',1050,'6a4460fe86cbb324aefc4844142a18bee896e01e28ef1524ae0d2c8754565dbb'),
    ('journal','satan-journal',130,'e2d18cfac3eb39a566b8a8164ed5f71087f2558e180532812c4329fb9bde7d6f'),
)


RESCUE_SAVE = 'e38859eff6fb7f546877fbf9893cba0c37380015eab4ad9278cc10f73b7d3241'
RESCUE = (
    ('school','load-slot-one',1050,STAGES[2][3]),
    ('rescue','red-shark-rescue',11106,'51b28272d2e2780ae2f84fa4766d43a98f731b2ce90baf90188dffbf4cc44adb'),
    ('restart','load-slot-one',1050,'c7da86823860ebc08a74e8d375fba7f2512d8b71a98cfa8a6e3e98f29724ba28'),
    ('journal','satan-journal',130,'6480fc89e79b5c3af9af87665344e8839d3708e43c4df53fccc3ce7ee0fe806b'),
)


CIRCUS_SAVE = '166ad9b5d8bd9285e9e9150790eddfaa098a0a6650a1ffd9b0dabd89f6c6cecc'
CIRCUS = (
    RESCUE[0],
    ('circus','musaka-complete',26793,'1167bb32f78c4467e5a471f9ffdd325b41661df84e7e5b32021ae4f3b3d817e8'),
    ('restart','load-slot-one',1050,'b7b982f04a64d2c09b33754dfde42c0a7777ea2f219e7ae8d693ef21802e14cd'),
    ('journal','satan-journal',130,'f18120d37b6ef7e9f7d167abe308c8f74f6b0ba055c911715378b5c2cf853278'),
)


DISTRICT_SAVE = '73fa1fcf1ca8638f9b5e185b11c27c99a6a645423cfb018e51fe36a7aaef2a1b'
FLIGHT = (
    ('city','load-slot-one',1050,CIRCUS[2][3]),
    ('district','musaka-flight',3643,'cd5c66b3945c5a61995433b8520bced51582ee2517663d89df412a8467b00bcc'),
    ('restart','load-slot-one',1050,'99ec70a1c5a39ec828f325f09abf81c10a870cc9a7d529fb3f7ff5ef8aad3c5b'),
    ('chapter3','tournament-world',8152,'1e0e4ddb232b39b3554cca1769d1e59291d4610aa14ef740996cf89e43369c1d'),
)


TOURNAMENT_SAVE = '0e67c2d2bf9df241cd48ed3b30f05acc868f0ce695d37cdd986c8229eb0925a7'
TOURNAMENT = (
    ('district','load-slot-one',1050,FLIGHT[2][3]),
    ('tournament','chapter3-save',9650,'2560107b518e88678615c4c54b3dbd15d5ca840f72840627706061bb90c761bd'),
    ('restart','load-slot-one',1050,'aec5dd685ff3e9744e7251930f2dd7e4617494aa3f24b4c4619b4857ccbef801'),
    ('journal','satan-journal',130,'0f0539ae5708766fdcd91fa751cc933761281dcc62a08243f213c4530c33c40d'),
)


FOREST_SAVE = '0bcf6c8f25c4b2bdd4529ad943e0da8525f26720295ebe8751b29c3e4f293f32'
FOREST = (
    ('district','load-slot-one',1050,TOURNAMENT[2][3]),
    ('forest','forest-level65',16434,'adf60db2a4e72fe89c6311f6fc85cc56755322d8a857f97429318c33f802733d'),
    ('restart','load-slot-one',1050,'f89e4ff4e9764f349e1562d64c433e6cc3584c3938200aef69a4e67074a4afbd'),
    TOURNAMENT[3],
)


GOTEN = (
    ('district','load-slot-one',1050,FOREST[2][3]),
    ('goten','goten-spar',10551,'f2d67b84d71e18437288163b680982de73eb19a8aa94b33fb087bc2a40af3ea3'),
)


PARK_SAVE = '4b0a89521d201f736998154cc1fe701013ced5d26a27fe51b041b7be5a88f747'
GRAVITY = (
    GOTEN[0],
    ('park','gravity-park',21740,'e11c7bc7a338e2cafa498a9ddd7e9ea42ebc3749f72ffcd8f736f6ca5199fbf8'),
    ('restart','load-slot-one',1050,'d6a8f0e3d193c564cd0885a76c020310aa96df8492680c810e524b07ba27ad3a'),
    ('journal','satan-journal',130,'04342e7ca44a032d422234cd79e681e8bb70d12c32fda104c7a415e40371d978'),
)


VENUE = (
    ('park','load-slot-one',1050,GRAVITY[2][3]),
    ('venue','world-flight',6104,'26e737f14535097e6e21184f1bf43a068fd243bb6e84af2eeef8e5404169f026'),
)

PRELIMS = (
    VENUE[0],
    ('prelims','world-prelims',14304,'13ec90260b624ea5afa08d88d2ab774113aaf7362747d48b36706bf7b042a7ac'),
)

ADULT_SAVE = '212015d7fe44c77bc2e5e6e2c33f8bbaae36dea4f90b953183168e3e083a6cb3'
JUNIOR = PRELIMS + (
    ('junior','junior-room',24232,'7fda4372c7953f13de9e967de036bc03cac26f9196b7242f08f8368a9de31579'),
    ('room','room-save',789,'f703bc2309b314e92d6ce54d6cd6b9a672ed59c664fe7b5b5a9e504594c10060'),
    ('restart','load-slot-one',1050,'b4f01b5615360e76d776074ff46c8f9da9de155d613a6cdfa663d1d2a925bc3b'),
    ('journal','satan-journal',130,'f18120d37b6ef7e9f7d167abe308c8f74f6b0ba055c911715378b5c2cf853278'),
)

LOOKOUT_SAVE = 'de0cb4994fed31660be6af1ec0fec73d5e7bd0c8bb72280c204dbef817b8075f'
VIDEL = (
    ('stadium','load-slot-one',1050,JUNIOR[4][3]),
    ('knockdown','videl-knockdown',8026,'b9b1738d4a4d8f5f4c1716aebb69eda166b3dc1aaeaea6a4110b6390cbf1b498'),
)
VIDEL_LOSS = VIDEL + (
    ('defeat','videl-respawn',2480,'d60dd6a48e1be36e63bbf1079eac736425af22410e2d8b549356d5345a29aa5b'),
    ('title','videl-title',260,'bb29479062aa10e3912a3f3bb347dfcd4bd5843d21ec4a46ce8a9e92e8cc812d'),
)
LOOKOUT = VIDEL + (
    ('lookout','lookout-save',8366,'aae09b728ddeef200fec8fff2b29d6ee9b6a27a1f587701ddabdb699e046d3e2'),
    ('restart','load-slot-one',1050,'a0ee3aec916330117cfba3a7dfd6008b6566b353297e9f39aef2c3378bb66661'),
    ('journal','satan-journal',130,'3b2d254493e08b8e062bad7adecab155e46faaca7d577da86f957d23a15a48ca'),
)

PAPAYA_SAVE = 'c1a7673e56edd513d05902b872fc603c03d01a1aa13c1a79d90baa155f8e3434'
KARIN = (
    ('lookout','load-slot-one',1050,LOOKOUT[-2][3]),
    ('bean','karin-bean',4621,'b82e502ec7d5afa5bb6a12833538c3cbc0a4e166b24f3009b167688f669a4bb2'),
    ('restart','load-slot-one',1050,'7c23de38cf24ea3acacc1797b6d14baeeb166c392aa257350418c66d85b0cee3'),
    JUNIOR[-1],
)

GOHAN_LOSS_SAVE = '0747811d135039e222116ca8b8be8326ce0101d7f88d8ba52aca3decb9dba417'
GOHAN_LOSS = (
    ('papaya','load-slot-one',1050,KARIN[-2][3]),
    ('defeat','gohan-loss',11755,'51900b26e12d5e7f8a212e4ddace56e7c0ee0a371d7a96e60a5450a55da07941'),
    *KARIN[-2:],
)

# Scenes without an EEPROM write have no expected save and cannot serve
# as a starting point for the next battery-save regression.
ROUTES_BY_MODE = {
    'mission': (STAGES,HERO,SCHOOL),
    'rescue': (RESCUE,SCHOOL,RESCUE_SAVE),
    'circus': (CIRCUS,SCHOOL,CIRCUS_SAVE),
    'flight': (FLIGHT,CIRCUS_SAVE,DISTRICT_SAVE),
    'tournament': (TOURNAMENT,DISTRICT_SAVE,TOURNAMENT_SAVE),
    'forest': (FOREST,TOURNAMENT_SAVE,FOREST_SAVE),
    'goten': (GOTEN,FOREST_SAVE,None),
    'gravity': (GRAVITY,FOREST_SAVE,PARK_SAVE),
    'venue': (VENUE,PARK_SAVE,None),
    'prelims': (PRELIMS,PARK_SAVE,None),
    'junior': (JUNIOR,PARK_SAVE,ADULT_SAVE),
    'videl_loss': (VIDEL_LOSS,ADULT_SAVE,None),
    'gohan_loss': (GOHAN_LOSS,PAPAYA_SAVE,GOHAN_LOSS_SAVE),
    'karin': (KARIN,LOOKOUT_SAVE,PAPAYA_SAVE),
    'lookout': (LOOKOUT,ADULT_SAVE,LOOKOUT_SAVE),
}



# Shorter dialogue changes the second round and the in-game save timer.
# A replay must match a single revision from the opening to the last save.
V6 = '0fecf5d85eb979ca12fd8393465e0c7c58c4f129e625d8dedd37d2c306e8be29'
LOOKOUT_V6_SAVE = '09dcdea4a4bf0207bd4449d44a0c9f52988a086290c60c663199060bb69c2d49'
PAPAYA_V6_SAVE = '5df675caaac8319cb1eb20cf18188fa8cd43f5fb3597b94f97cc82e0cb7c8484'
GOHAN_LOSS_V6_SAVE = 'f0c1efad76fe88c16f61ccc0d85ac1fb65c7806753441aa875226b85161eb84e'
LOOKOUT_V6 = (
    VIDEL[0],
    ('knockdown','videl-knockdown',8026,'9c45bba6eac858357a837d218721de06eda8dcd01ea03fa64cc481f44c2c11fe'),
    ('lookout','lookout-v6',8582,'0782961eb0d657a6b9a2664ba31a77bf24ac9504aa20c946ffc374f866c9f8c4'),
    *LOOKOUT[-2:],
)



BABIDI_SAVE = '24f233388b9515524c77bf015d57cbdd76e3aafb858818377f02a23b5adefbac'
BABIDI = (
    GOHAN_LOSS[0],
    ('pursuit','gohan-win',15263,'f1b502db2bec57e6869dd0882accab19ba98a30db7d736123ffc95a1f80ef28a'),
    ('landing','newland',4656,'12c2469a7569c73ab64f3af99f592d9cba117373af5c8f6dfb9080945fd8e0f3'),
    ('save','babidi-save',351,'6082004fb481f7be0ce5cfa47c2fd63eb8a28e845281cb215bc4b3b5a18fe2ea'),
    ('restart','load-slot-one',1050,'8447d5766e86589076f6f82c3c60e02714f88cb6820f8bc60ca19542950e23db'),
    ('journal','satan-journal',130,'29f4336a9a407b9841b9ffe1caf37202e12b43f09892721581f54e26b2c7ef32'),
)



V8 = 'b8ce962d2bdfb560f64b655b2c4911b4dd237a10022616548fe10c6a7000908d'
V7 = '77427e93f6733b1946e6723537be26477500e899a85a950cc73b33314a0de732'
FOREST_START = ('forest','load-slot-one',1050,BABIDI[-2][3])
GATE_GOHAN = (
    FOREST_START,
    ('message', 'gate-gohan', 1019, 'd146362bf1e0091f12fb407880e07d893a1ed03206839424f7b0688a752f23a3'),
)
GATE_GOKU = (
    FOREST_START,
    ('switch', 'forest-switch', 325, '38f5a8a8c9c422a0a07198d8f2868bbdba6ba654554f2995ce24212ecfbb71db'),
    ('message', 'gate-goku', 1402, '83939a828908be3415eb28dd5d9b159b16fb4d5084d032e03421b40c15e7bd45'),
)


GOKU_EAST = GATE_GOKU[:2] + (
    ('bridge','goku-east',4141,'3ffd6d78c30ea20ac8fabb647cd5d1a2b4c788ae597087fe2af0c063f3c01b77'),
)


BRIDGE_TRAINING = GOKU_EAST + (
    ('level66', 'goku-66', 3832, '02802846ebad10b0f1f37ad68ae668279ae3569c0bebd48804bdfb82f8d7da43'),
    ('level67', 'goku-67', 8693, '894f059ee078320867771b832675c5e26a293ddb3834b4d92ac68875d5026b2c'),
    ('level68', 'goku-68', 10226, '4b5d4c7417db9fd3ddf465b623f7321c3dd2d8272e813b70d11d3d3c57e367a9'),
    ('level69', 'goku-69', 13807, 'e5932fd1fc5639d8260dda8f87c6f40df5e8f09b7f427604777d7bd2a163adde'),
    ('level70', 'goku-70', 11480, '15a10037c4b2b4a817dc505de38820df15cf6a6581d8a1b66bf9d47978bdd94c'),
)


EAST70_SAVE = '9299a3f7717fc9f59127b55e7cea0d08a5046d5059aeae2a13676c02111a4dba'
EAST70 = BRIDGE_TRAINING + (
    ('district','east-save70',876,'c5c07da8233cf1b1435e45b43e54ebab7764800e335518ca97782f0020880f1b'),
    ('restart','load-slot-one',1050,'4702132536fa609f00393a0e754d8acd1529be04d650e9dcfcb61fb395bbb305'),
    ('status','east-status70',95,'c140c6d91654538af33d7a6f749df1a1f9889699e69f8be358c7adb8756166f3'),
)
OPEN_FOREST = (
    ('district','load-slot-one',1050,EAST70[-2][3]),
    ('beyond','open-forest',2729,'aa51dfdf20e2482fc8c10202b73eebf297f321fdcce26c2c46aad8a74cbe4353'),
)


FIRST_MAJIN = OPEN_FOREST + (
    ('clearing','majin-four',2920,'01293f258d0b856425d70a67202b5e9beb60afe35c54d2232ef581ef36b72ace'),
)
FOREST_MAP = FIRST_MAJIN + (
    ('map','forest-map',95,'050c8642671192e711f67ab9198ece0f8ee1263599ba5752e2a3491f1128b422'),
)
NORTH = FIRST_MAJIN + (
    ('north','majin-north',1670,'c511006d88fed48ffc433f6b028780b670949be9522b2e0a318a0f5613afdd46'),
)


MOUNTAIN = NORTH + (
    ('cliff','majin-mountain',5475,'41fb92c6a73c7d578134fa3a9316c5b875a3c3cc85ecf15afe3bf6f86c805a54'),
    ('stairs','destroyer',1100,'e411ee8231160a732067471ba2e5d67555991edb78ec614e7f813f1d8848c4f3'),
)


MOUNTAIN_SAVE = '07d913cadd9fd54ba741370f5301da2e862b54b2a53070e11bb4ceaa216f8a3f'
SUMMIT = MOUNTAIN + (
    ('summit','summit-save',1159,'f29d6efaff3e5c02d68358c8a82cd68e99a7adca6644bb616b7020bf2f4916c3'),
    ('restart','load-slot-one',1050,'730a344b7dd8d9ea08a1b9edf562c2c9842db94613a129b9af0a43b1d0a13bdb'),
    ('status','east-status70',95,'4dd4ffab10612df4b427365e199e8733c3191bef80c08671561f40e2c587bb4c'),
)


SHIP_ARRIVAL = (
    ('forest','load-slot-one',1050,SUMMIT[-2][3]),
    ('arrival','ship-arrival',3797,'a82f77f0a4bdd2ab2f9829538b506dccb32f9f85085982353eb64d12eb0770be'),
    ('objective','ship-objective',4080,'a7ee2b80d3466bb3f174d2eadc98ff4dd952ae17e022ea61847f77b39660caf9'),
)


SHIP_SAVE = '8b51e9fc09a870ff9443014a3ada06d0179b6bb45e87f69d5b991f2896bb2125'
SHIP_V8 = (
    SHIP_ARRIVAL[0],
    ('arrival','ship-arrival',3797,'024d7e40b29c3d9510d25412c4fee4fd8f13c732bb76d56b01f67fbf4c2f9a39'),
    ('objective','ship-objective-v8',4685,'5cb8989a464492d9ffd972b09f231e6244605c165a04972a7f2cf8f24cec8fd4'),
    ('return','ship-return',1296,'d9fe7f2f436200c862b03fbe8e2517a43f10a425f07f18e7993e66f0261d6949'),
    ('restart','load-slot-one',1050,'57e9cb3a13e821dfc4f9faf0ed1615e51da5d0c4f565ce46efa45da0a0955af7'),
    ('journal','satan-journal',130,'a69f0accc0e9bf9452223cd790e0746bb7193b8b8c498505846a6e43ff45fc26'),
)


SHIP_GATE = (
    ('forest','load-slot-one',1050,SHIP_V8[-2][3]),
    ('warning','ship-gate',1838,'72e32ebc9290d49f93e720c62eed336c7cbe969eb94476cdb881271892aa0c86'),
)


GOHAN70_SAVE = 'ef0bce257059c6205ef3826b7880aaf59d8534050194318706014b800bb4ae13'
GOHAN70 = (
    SHIP_GATE[0],
    ('level67','hill-67',3991,'18ff6979d897732787925c782620f7362ba86a18fe767ffed5bd5eb6b5035cde'),
    ('level69','hill-69',2938,'563070255ad1302cb7774e0639e4534cf500fab45a2f3ee8385e8143bbc477f2'),
    ('save','hill-save70',2749,'b84353503d5131383afaf6a20b53d784d88223776887d0f8b0f6aa2ddb85af76'),
    ('restart','load-slot-one',1050,'dd3dc5463e7fa1c4aba1ba87fbb7054b6d1a07249924cd9087a4f930f7b21e95'),
    ('status','east-status70',95,'74abebcf59c55259043f4af82b533e6a2a8efede0344d6148337ae4bfa209978'),
)


GOHAN77_SAVE = 'f4c50a84b9d303ebaa8a06c102b146b703e712892ac5996b78dab54555fc1298'
GOHAN77 = (
    ('forest','load-slot-one',1050,GOHAN70[-2][3]),
    ('training','hill-save77',22332,'277dc4bf924ad5710ab94bf77783233d883268d99e65b6b3ad3ad6592b5dc2a2'),
    ('restart','load-slot-one',1050,'fa494b9ff0bd7e8400c3da78027c429e575830ba7c27ce4fe0e649ba1c98aa20'),
    ('status','east-status70',95,'ebe8de45933c62b160d04c05ba03fbd143637b1b7bd431f9de745a3200756da7'),
)


GOHAN85_SAVE = '958833bc2e2baf1655ff86c8160efaa259cfe1f69d00b0c2d6fa76e447aa7ee9'
GOHAN85 = (
    ('forest','load-slot-one',1050,GOHAN77[-2][3]),
    ('level79','hill-79',14462,'fd4cdc597c39628a676d0ae7578558ca144b5d751bbf6b0dedddd5584b175de6'),
    ('level80','hill-80',3778,'204ca0fb0ccfe9ae7a95964af652826b8fbff2276a4cb25983af528af1a35b29'),
    ('level82','hill-82',11373,'5ce5b5f5b680e18816e9372750412f01f634f271a8c26d5fc1cff9ec0562b2e5'),
    ('level83','hill-83',8788,'40d71799c21108d45e61c9289b63fd4f665da571fc6815f22e88c3e6ea8cba06'),
    ('training','hill-save85',10656,'e50d7e05da14740155031db20c2837cc7e3dd1f0ccf71c662d5f8039bcb6d59f'),
    ('restart','load-slot-one',1050,'31130c1b66158e9a7e2bdc5fda7745c2985404c9c69cf244ea3c58b81266a635'),
    ('status','east-status70',95,'6beb1087a9092ad890c0327c7aea7a545a9e16f0e7af76bbcce4e28671232cca'),
)


INSIDE_SAVE = '16eb9c97542286549a5752de66ac474e0f282ab37842638e8b4f1d1b3e0cdef3'
INSIDE = (
    ('forest','load-slot-one',1050,GOHAN85[-2][3]),
    ('entry','ship-enter',2955,'84de2bf5aa974dc33b090768b1bc13e211cd05f6c0141a9b9c885e50e7fe60cb'),
    ('restart','load-slot-one',1050,'def31c0125434a7aecb0430d8bc9458f1f2f5d54e32752a703406072e8e94bc9'),
    ('journal','satan-journal',130,'a69f0accc0e9bf9452223cd790e0746bb7193b8b8c498505846a6e43ff45fc26'),
)


INTERIOR_START = ('ship','load-slot-one',1050,INSIDE[-2][3])
INVENTORY = (INTERIOR_START,
    ('inventory','ship-inventory',356,'d39f3a66c3690a5a007edd7f0217a6160d7829eb7f33c237ec1960c5756c743a'),
)
CRYSTAL = (INTERIOR_START,
    ('crystal','ship-crystal',3445,'c703a87c14d8e6aa18c16e2b0de42198f5cae8445d387c70a87860c9554f746a'),
)
CORRIDOR = (INTERIOR_START,
    ('corridor','ship-corridor',1651,'a0fad7a859c0f6c6925d02d4aa00bf343cf39ba9603b962cb7b2edeca85572d9'),
)


def routes_for(overlay):
    if overlay in (V7,V8):
        extra = {}
        if overlay == V8:
            extra.update(inventory=(INVENTORY,INSIDE_SAVE,None),
                         crystal=(CRYSTAL,INSIDE_SAVE,None),
                         corridor=(CORRIDOR,INSIDE_SAVE,None),
                         inside=(INSIDE,GOHAN85_SAVE,INSIDE_SAVE),
                         gohan85=(GOHAN85,GOHAN77_SAVE,GOHAN85_SAVE),
                         gohan77=(GOHAN77,GOHAN70_SAVE,GOHAN77_SAVE),
                         ship_gate=(SHIP_GATE,SHIP_SAVE,None),
                         gohan70=(GOHAN70,SHIP_SAVE,GOHAN70_SAVE))
        return dict(ROUTES_BY_MODE,**extra,
                    ship=((SHIP_V8,MOUNTAIN_SAVE,SHIP_SAVE) if overlay == V8 else
                          (SHIP_ARRIVAL,MOUNTAIN_SAVE,None)),
                    summit=(SUMMIT,EAST70_SAVE,MOUNTAIN_SAVE),
                    mountain=(MOUNTAIN,EAST70_SAVE,None),
                    forest_map=(FOREST_MAP,EAST70_SAVE,None),
                    north=(NORTH,EAST70_SAVE,None),
                    training70=(EAST70,BABIDI_SAVE,EAST70_SAVE),
                    open_forest=(OPEN_FOREST,EAST70_SAVE,None),
                    goku_east=(GOKU_EAST,BABIDI_SAVE,None),
                    gate_gohan=(GATE_GOHAN,BABIDI_SAVE,None),
                    gate_goku=(GATE_GOKU,BABIDI_SAVE,None))
    if overlay != V6:
        return ROUTES_BY_MODE
    return dict(ROUTES_BY_MODE,
                babidi=(BABIDI,PAPAYA_V6_SAVE,BABIDI_SAVE),
                lookout=(LOOKOUT_V6,ADULT_SAVE,LOOKOUT_V6_SAVE),
                karin=(KARIN,LOOKOUT_V6_SAVE,PAPAYA_V6_SAVE),
                gohan_loss=(GOHAN_LOSS,PAPAYA_V6_SAVE,GOHAN_LOSS_V6_SAVE))


def run(args):
    routes = routes_for(digest(args.overlay)) if args.overlay else ROUTES_BY_MODE
    require(not getattr(args,'babidi',False) or 'babidi' in routes,'Babidi route requires es-ES v6')
    for mode in ('ship_gate','gohan70','gohan77','gohan85','inside','inventory','crystal','corridor'):
        require(not getattr(args,mode,False) or mode in routes,f'{mode} requires es-ES v8')
    for gate in ('gate_gohan','gate_goku','goku_east','training70','open_forest','forest_map','north','mountain','summit','ship'):
        require(not getattr(args,gate,False) or gate in routes,'Forest gate requires es-ES v7 or v8')
    selected = [k for k in routes if getattr(args,k,False)]
    require(len(selected)<=1,'Choose a single campaign route')
    stages,initial,expected = routes[selected[0] if selected else 'mission']
    out = args.output.resolve()
    require(not out.is_relative_to(ROOT) and digest(args.save)==initial,'Unexpected campaign checkpoint')
    if args.audit:
        require(len(args.audit)==len(stages),'Wrong number of checkpoint folders')
    out.mkdir(parents=True,exist_ok=False)
    options = {k:getattr(args,k) for k in ('exe','rom','config','bios','overlay')}
    summary = {}
    folders = args.audit or [out/name for name,*_ in stages]
    # Save routes end with a write, cold restart and a final scene.
    write = len(stages)-3 if expected is not None else None
    for i, (name,route,frames,picture) in enumerate(stages):
        folder = folders[i]
        script = ROUTES/(route+'.txt')
        save = args.save if i == 0 else None
        if write is not None and i == write+1:
            save = folders[write]/'run.sav'
        resume = folders[i-1] if save is None else None
        if not args.audit:
            replay(argparse.Namespace(**options,inputs=script,output=folder,frames=frames,
                   save=save,resume=resume,expect_save=i==write,reference=None,shortcuts=False))
        info = json.loads((folder/'report.json').read_text())
        for key in ('exe','rom','config','overlay'):
            require(info[key]==digest(options[key]),f'{name} changed {key}')
        start = summary[stages[i-1][0]]['end_frame'] if resume else 0
        events = ''.join(trace(script.read_text().splitlines(),start))
        require(info['inputs']==digest(script) and (folder/'input.csv').read_text()==events and
                info['start_frame']==start and info['frames']==frames and info['end_frame']==start+frames
                and not info['shortcuts'],f'{name} timing or input changed')
        require(info.get('initial_state')==(digest(resume/'last.state') if resume else None) and
                info.get('initial_save')==(digest(save) if save else None),f'{name} wrong start')
        require(info['last_png']==digest(folder/'last.png')==picture and
                info['state']==digest(folder/'last.state'),f'{name} unexpected result')
        if save is None and i!=write:
            require('final_save' not in info and not (folder/'run.sav').exists(),
                    'Unexpected save in the scene')
        else:
            require(info['final_save']==digest(folder/'run.sav')==(initial if i==0 else expected),
                    f'{name} unexpected EEPROM')
        log = (folder/'run.log').read_text(errors='replace')
        require('self_heal_coverage=FULLY_STATIC dispatch_misses=0 interpreted_insns=0 healed_native=0' in log
                and 'locale=es-ES entries=4200' in log and 'gameplay_shortcuts=off' in log,
                f'{name} missing runtime verification')
        require(log.count('save_flushed ') == int(i == write), f'{name} unexpected save count')
        summary[name] = info
    require(digest(args.save)==initial,'Source changed')
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    print('PASS',stages[-1][0]+' scene' if expected is None else 'save, restart and '+stages[-1][0])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('exe','config','rom','bios','overlay','save','output'):
        cli.add_argument('--'+key,type=Path,required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--videl-loss',action='store_true',help='Check the losing branch after the first knockdown')
    mode.add_argument('--gohan70',action='store_true',help='Train Gohan west of the ship and verify level 70')
    mode.add_argument('--gohan77',action='store_true',help='Train Gohan from level 70 to 77 and reload')
    mode.add_argument('--gohan85',action='store_true',help='Train Gohan from level 77 to 85 and reload')
    mode.add_argument('--inventory',action='store_true',help='Cancel and reopen an inventory item inside the ship')
    mode.add_argument('--crystal',action='store_true',help='Check the first crystal and its guards')
    mode.add_argument('--corridor',action='store_true',help='Cross the corridor to the next crystal')
    mode.add_argument('--inside',action='store_true',help='Open the level 85 gate and save inside the ship')
    mode.add_argument('--ship-gate',action='store_true',help='Check the level 85 warning outside the ship')
    mode.add_argument('--ship',action='store_true',help='Switch to Gohan and trigger the ship entry objective')
    mode.add_argument('--summit',action='store_true',help='Save east of the mountain and verify Goku after restart')
    mode.add_argument('--mountain',action='store_true',help='Cross the forest, defeat the Destroyer and climb the stairs')
    mode.add_argument('--forest-map',action='store_true',help='Clear the first area and inspect its map')
    mode.add_argument('--north',action='store_true',help='Clear both groups of four Majin Fighters and head north')
    mode.add_argument('--open-forest',action='store_true',help='Fly back and enter the forest past the level gate')
    mode.add_argument('--training70',action='store_true',help='Train Goku to level 70 from the Southwest Forest')
    mode.add_argument('--goku-east',action='store_true',help='Fly from the forest to the East District and clear the bridge')
    mode.add_argument('--gate-gohan',action='store_true',help='Check the wrong character warning in the forest')
    mode.add_argument('--gate-goku',action='store_true',help='Switch to Goku and check the level requirement')
    mode.add_argument('--babidi',action='store_true',help='Defeat both attackers, follow Kibito and save after landing')
    mode.add_argument('--gohan-loss',action='store_true',help='Lose to both attackers and verify the return to Papaya Island')
    mode.add_argument('--karin',action='store_true',help='Collect a Senzu Bean and return to Papaya Island')
    mode.add_argument('--lookout',action='store_true',help='Fight as Videl and fly to the Lookout with Goku')
    mode.add_argument('--junior',action='store_true',help='Complete the Junior Division and return to Gohan')
    mode.add_argument('--prelims',action='store_true',help='Register Trunks and Gohan and reach the waiting room')
    mode.add_argument('--venue',action='store_true',help='Meet Bulma and fly to the tournament grounds')
    mode.add_argument('--gravity',action='store_true',help='Complete both training scenes and save at West City park')
    mode.add_argument('--goten',action='store_true',help='Dodge rocks and spar with Goten before switching to Trunks')
    mode.add_argument('--forest',action='store_true',help='Train Gohan to level 65 and save back home')
    mode.add_argument('--tournament',action='store_true',help='Start in the district and save in chapter 3')
    mode.add_argument('--flight',action='store_true',help='Fly home after the circus and verify chapter 3')
    mode.add_argument('--circus',action='store_true',help='Start at school and continue through the circus')
    mode.add_argument('--rescue',action='store_true',help='Start at school and rescue the mayor')
    cli.add_argument('--audit',nargs='+',type=Path,metavar='CHECKPOINT')
    run(cli.parse_args())
