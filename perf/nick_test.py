from tcp_user import TcpClient
from locust import User, task, between
from random import randint

nicks = [
    "Steve", "Joe", "Sue", "Sally",
    "John", "April", "Justin", "Jake",
    "Peter", "Emmy", "Marry", "Owen",
    "Bart", "Alice", "Bob", "Jacob",
    'Darkmoth', 'Wolffang', 'Voidgear', 'Emberfox', 'Soltoad', 'Fogfang', 'Swanibis', 'Lakefox',
    'Steelcode', 'Blueorca', 'Mistrat', 'Lakevole', 'Starspark', 'Rookdrake', 'Rosewren', 'Coldwolf',
    'Wildbit', 'Galedrake', 'Ghostdove', 'Stormelk', 'Wildwren', 'Steelfrog', 'Galesquid', 'Bluecat',
    'Solfrog', 'Jetnode', 'Starduck', 'Pinesnap', 'Galeant', 'Sandshark', 'Dawncore', 'Fogboar',
    'Hexchip', 'Hexleaf', 'Wavejay', 'Mistsnap', 'Saltpuff', 'Skywolf', 'Swanfang', 'Snowdrake',
    'Windduck', 'Swanape', 'Thornchip', 'Snowseal', 'Coalsquid', 'Rookimp', 'Oakgoat', 'Tealcloud',
    'Plumhare', 'Stoneelk', 'Jetpony', 'Emberrook', 'Swandash', 'Wrenelk', 'Solbee', 'Foglark',
    'Jademole', 'Fogfern', 'Novatrout', 'Tideimp', 'Wavewasp', 'Rookjay', 'Graynode', 'Pinecore',
    'Stormwren', 'Sundash', 'Novawasp', 'Galecore', 'Wavepuff', 'Rosebug', 'Reedbear', 'Coalarc',
    'Wrenjay', 'Steelmage', 'Onyxfish', 'Coalsnake', 'Byteslug', 'Leafdrake', 'Hazeslug', 'Dawnseal',
    'Dusthawk', 'Kitelynx', 'Kitespark', 'Saltbird', 'Snowelk', 'Fogjay', 'Sandtwig', 'Crowmoth',
    'Hexseed', 'Ironbear', 'Onyxsnake', 'Grayyak', 'Hazelark', 'Zinchive', 'Lakeowl', 'Hazeviper',
    'Fluxtrout', 'Skylark', 'Rainpuff', 'Fluxeel', 'Hazenode', 'Dustmoth', 'Jetsnake', 'Silksquid',
    'Swanslug', 'Steelfish', 'Grayduck', 'Swanarc', 'Reedgoat', 'Stormleaf', 'Stormpike', 'Ashrat',
    'Novatick', 'Ghostimp', 'Wrenlion', 'Runehare', 'Bytetwig', 'Coalboar', 'Lakekey', 'Reedtwig',
    'Onyxdeer', 'Thornmink', 'Wolfpine', 'Crowstag', 'Firebat', 'Limeray', 'Jadesquid', 'Mosswolf',
    'Duneorca', 'Opalwolf', 'Wildowl', 'Mistmoth', 'Rookdash', 'Rainray', 'Runenode', 'Stonepony',
    'Windwren', 'Tealhive', 'Roseswan', 'Rustdrake', 'Voidvole', 'Sageslug', 'Solmage', 'Thornhare',
    'Moonclaw', 'Tealtwig', 'Voidtick', 'Pixelbolt', 'Sagebit', 'Skylizard', 'Echocode', 'Tidekoi',
    'Stormmage', 'Stoneboar', 'Ashlion', 'Fireimp', 'Dawnfish', 'Thornbug', 'Galerook', 'Ironflame',
    'Lakebit', 'Mossfish', 'Darkray', 'Oakbug', 'Dawnfang', 'Wavebit', 'Flintlion', 'Reedfrog',
    'Mistibis', 'Galecrab', 'Westquill', 'Rosespark', 'Wavebat', 'Neonorca', 'Runekoi', 'Fogarc',
    'Saltowl', 'Frostseed', 'Darkhare', 'Rosegear', 'Dawnchip', 'Wavesquid', 'Kitewasp', 'Dunetrout',
    'Onyxpixie', 'Mosslynx', 'Mistbit', 'Windtick', 'Stonerook', 'Pixelbug', 'Mosspixie', 'Glowpony',
    'Rainpike', 'Darkduck', 'Hexwolf', 'Roseseal', 'Jadeshark', 'Hazeant', 'Swanhawk', 'Rifttick',
    'Embercore', 'Darkbot', 'Starowl', 'Tidemage', 'Sandpixie', 'Coalstag', 'Roselynx', 'Byteant',
    'Rosemoth', 'Plumclaw', 'Firecat', 'Blueowl', 'Rainclaw', 'Galetrout', 'Swaneel', 'Ferncloud',
    'Onyxnode', 'Wildfly', 'Voidyak', 'Rosemink', 'Runeimp', 'Windbird', 'Graycrab', 'Echofox',
    'Pinedash', 'Icecore', 'Westpixie', 'Zincleaf', 'Fluxstag', 'Bluerat', 'Glowibis', 'Reedarc',
    'Zincgoat', 'Moonfern', 'Swanrook', 'Onyxowl', 'Salttoad', 'Bytekoi', 'Coalrat', 'Fernfang',
    'Coldfish', 'Blueleaf', 'Sandboar', 'Wolfpuff', 'Irongear', 'Rookfang', 'Duneswan', 'Fluxpine',
    'Embertick', 'Fernbee', 'Hazetoad', 'Kitecloud', 'Opaljay', 'Mistarc', 'Starray', 'Saltray',
    'Fogfrog', 'Westcode', 'Hexpike', 'Grayslug', 'Rustswan', 'Runebit', 'Jetdash', 'Graykoi',
    'Sunimp', 'Wrenant', 'Ferncore', 'Neonwolf', 'Wrenfrog', 'Pixelgear', 'Solswan', 'Fernbit',
    'Reedtrout', 'Saltyak', 'Saltape', 'Windpine', 'Voidwren', 'Crowshark', 'Novasnap', 'Sageclaw',
    'Tidevole', 'Skycrab', 'Lakebot', 'Mossyak', 'Stonemoth', 'Coalelk', 'Leafstag', 'Silkdash',
    'Ironvole', 'Skydog', 'Lakemoth', 'Stormjay', 'Westflame', 'Novamink', 'Mistchip', 'Saltfrog',
    'Neonmink', 'Runepuff', 'Oakwasp', 'Saltsquid', 'Solcloud', 'Neontrout', 'Plumbee', 'Fogshark',
    'Rustfin', 'Saltdog', 'Echohive', 'Mistdog', 'Rustduck', 'Darkpine', 'Stormdash', 'Fogslug',
    'Steelseed', 'Bytelynx', 'Dunefish', 'Ironmink', 'Fernvole', 'Opalfrog', 'Stormsnap', 'Thorncore',
    'Wolfmole', 'Runeslug', 'Wildcloud', 'Oaksquid', 'Plumspark', 'Ghostbee', 'Limepony', 'Ashjay',
    'Ironfish', 'Emberleaf', 'Emberclaw', 'Voidelk', 'Steelorca', 'Glowviper', 'Plumelk', 'Silklion',
    'Lakewasp', 'Jetyak', 'Hazepine', 'Neonchip', 'Iceboar', 'Neonkey', 'Duneibis', 'Silkstag',
    'Rosewolf', 'Wildfish', 'Moonsquid', 'Dawnlion', 'Fireape', 'Sandibis', 'Plumbot', 'Sandwren',
    'Rusttick', 'Stonejay', 'Kitemoth', 'Coallynx', 'Skydove', 'Saltleaf', 'Voidwolf', 'Rosetick',
    'Snowvole', 'Fluxhare', 'Mistsnake', 'Novaflame', 'Fireelk', 'Tideseal', 'Pineowl', 'Novanode',
    'Hexsnake', 'Saltnode', 'Pixelwren', 'Coalbat', 'Dunebat', 'Sollizard', 'Silkswan', 'Crowbolt',
    'Graymole', 'Onyxcore', 'Coldorca', 'Soldove', 'Westtoad', 'Oakkey', 'Firestag', 'Crowsnake',
    'Dunebee', 'Glowspark', 'Tidefang', 'Dustleaf', 'Sagesquid', 'Hazerook', 'Rainram', 'Sagebot',
    'Mossfin', 'Blueslug', 'Tealwren', 'Tealeel', 'Dunecat', 'Tidedeer', 'Sagekey', 'Voidlion',
    'Dawndove', 'Bytecode', 'Rookeel', 'Fireibis', 'Leafseed', 'Neondrake', 'Rustsnap', 'Thornlynx',
    'Moonbug', 'Onyxhare', 'Grayseal', 'Dustquill', 'Limesnake', 'Hexape', 'Lakeseal', 'Kitelark',
    'Swanchip', 'Icebot', 'Mistbot', 'Stormray', 'Mosslark', 'Westbot', 'Flintstag', 'Ashleaf',
    'Hexdove', 'Wrenhawk', 'Dustbear', 'Jaderay', 'Jethawk', 'Fluxdeer', 'Stonechip', 'Crowray',
    'Jetswan', 'Rainflame', 'Ghostbird', 'Steelbit', 'Sunmage', 'Voidfern', 'Bytemoth', 'Windpony',
    'Wrentwig', 'Hazeorca', 'Plumdog', 'Snowwasp', 'Galedove', 'Ashray', 'Voidboar', 'Jadevole',
    'Darkwasp', 'Fluxrat', 'Tealdrake', 'Rainwren', 'Wolffish', 'Coldquill', 'Stormswan', 'Mossibis',
    'Galeflame', 'Icedeer', 'Flintbat', 'Pixelyak', 'Plumnode', 'Sunape', 'Tealfish', 'Onyxmole',
    'Roseduck', 'Rookstag', 'Pinetrout', 'Jadeibis', 'Raincrab', 'Ghostwolf', 'Voidsnake', 'Sunbolt',
    'Hazecat', 'Flintvole', 'Glowvole', 'Wrenduck', 'Dawnspark', 'Crowrat', 'Plumpike', 'Fernhare',
    'Limecore', 'Wavedeer', 'Flintdove', 'Irongoat', 'Jeteel', 'Onyxelk', 'Graypuff', 'Lynxape',
    'Wolfshark', 'Tideshark', 'Stonerat', 'Plumhive', 'Saltfin', 'Saltelk', 'Solbug', 'Saltpony',
    'Limebug', 'Jadetoad', 'Steelseal', 'Opalbird', 'Lakecode', 'Zincmage', 'Opalcode', 'Mossdove',
    'Silkfern', 'Leafpuff', 'Wrenbear', 'Irontoad', 'Rookorca', 'Galekey', 'Mossleaf', 'Crowchip',
    'Icevole', 'Galeape', 'Crowkey', 'Jadecode', 'Snowviper', 'Neondeer', 'Gloworca', 'Neoncrab',
    'Limelark', 'Darkleaf', 'Windbug', 'Silkpine', 'Reedpine', 'Fluxmage', 'Novaswan', 'Voidtrout',
    'Lynxhare', 'Riftsnake', 'Kitequill', 'Tidetwig', 'Flintpike', 'Firechip', 'Embercat', 'Mossswan',
    'Moontwig', 'Onyxkey', 'Byteeel', 'Zincspark', 'Coaldog', 'Steelpuff', 'Dustlark', 'Onyxtick',
    'Neonsnake', 'Snowape', 'Runesnap', 'Rustquill', 'Pinehive', 'Onyxfern', 'Wrenorca', 'Coldkoi',
    'Silkcode', 'Rustfrog', 'Fogyak', 'Coldstag', 'Iceimp', 'Onyxwasp', 'Glowwasp', 'Solwolf',
    'Steelfern', 'Voidseed', 'Dunewolf', 'Ashfox', 'Winddove', 'Ghosttoad', 'Wolfgoat', 'Swanfox',
    'Sandbird', 'Rainseed', 'Lynxtoad', 'Pinestag', 'Mistcore', 'Hazeray', 'Neontwig', 'Fluxfin',
    'Dunejay', 'Flintelk', 'Dunecode', 'Ghostmoth', 'Opalpine', 'Onyxleaf', 'Skynode', 'Stonedog',
    'Sagerook', 'Lynxflame', 'Mistlynx', 'Mosscat', 'Ashmole', 'Saltsnake', 'Echofrog', 'Sandtrout',
    'Wrenwasp', 'Windfish', 'Solbolt', 'Hazewolf', 'Wolflion', 'Starstag', 'Ironnode', 'Wrendove',
    'Rainmole', 'Windhare', 'Thornrook', 'Bluetick', 'Runespark', 'Pineorca', 'Windtrout', 'Lynxdog',
    'Sagevole', 'Kitepuff', 'Kitewren', 'Ironcrab', 'Galebat', 'Plumjay', 'Frostpine', 'Byteseal',
    'Pixelowl', 'Fogpixie', 'Mosspuff', 'Bluesquid', 'Colddove', 'Novajay', 'Bytewren', 'Mosspike',
    'Novaspark', 'Pixelduck', 'Zinctoad', 'Limetick', 'Byteseed', 'Swandeer', 'Glowimp', 'Wavecode',
    'Wavefly', 'Graytwig', 'Onyxmink', 'Ghostdeer', 'Bluebat', 'Byteflame', 'Fogwasp', 'Tealpixie',
    'Skydash', 'Swanswan', 'Rookdeer', 'Darkbat', 'Tealcrab', 'Pinemink', 'Mistyak', 'Flintape',
    'Icefly', 'Pixelimp', 'Dunewren', 'Wolfkey', 'Runecat', 'Icecat', 'Starseed', 'Dunebird',
    'Moonfang', 'Solape', 'Coalhawk', 'Fogpony', 'Echolynx', 'Sunduck', 'Rooktick', 'Wavewren',
    'Coalfang', 'Sandvole', 'Jadeimp', 'Fogrook', 'Frostwasp', 'Rainsquid', 'Glowmoth', 'Wolffin',
    'Dustfish', 'Opalwasp', 'Thornorca', 'Fluxwasp', 'Mossvole', 'Darkshark', 'Fernspark', 'Coldclaw',
    'Opalram', 'Saltkoi', 'Reedbot', 'Wrenarc', 'Voidgoat', 'Onyxmage', 'Wrendash', 'Asheel',
    'Rustibis', 'Neoncode', 'Moonhawk', 'Dunevole', 'Fernbat', 'Steellark', 'Darkbit', 'Zincelk',
    'Opallynx', 'Rainape', 'Crowfox', 'Mossseal', 'Ashfish', 'Oakbot', 'Dunemole', 'Pixelfly',
    'Sagepike', 'Fluxhive', 'Darkdove', 'Starbee', 'Echorook', 'Raindrake', 'Snowpuff', 'Fluxnode',
    'Swanelk', 'Galeshark', 'Sagemage', 'Flintorca', 'Swanflame', 'Raindog', 'Glowbird', 'Wavefish',
    'Windbolt', 'Dawnjay', 'Mistowl', 'Opalsnap', 'Skywasp', 'Bluelion', 'Icecode', 'Wrenchip',
    'Wolfcrab', 'Pixelmink', 'Silkseal', 'Coalfrog', 'Fluxfly', 'Ironcode', 'Sagebee', 'Icearc',
    'Leafdash', 'Wolfhawk', 'Icechip', 'Leafchip', 'Jadequill', 'Onyxfox', 'Pinedrake', 'Dawnpuff',
    'Limefang', 'Silkbug', 'Echobee', 'Sunhawk', 'Pinecrab', 'Moonseal', 'Sageimp', 'Glowgoat',
    'Wildleaf', 'Ghostbit', 'Kitefang', 'Crownode', 'Crowduck', 'Fogdove', 'Ashcode', 'Sunwolf',
    'Dawnmoth', 'Wolfsnake', 'Frostmage', 'Dunefrog', 'Limetoad', 'Firetick', 'Ashfern', 'Ferngear',
    'Pixeltwig', 'Rainbolt', 'Stardog', 'Bluetoad', 'Stararc', 'Silkshark', 'Saltstag', 'Saltpixie',
    'Windlynx', 'Stonepike', 'Mistdeer', 'Steelowl', 'Wrenbat', 'Swanfish', 'Tealstag', 'Dunegoat',
    'Kiteowl', 'Jetbat', 'Darkcat', 'Sagemoth', 'Rainquill', 'Embergear', 'Kitefox', 'Voidclaw',
    'Coalnode', 'Steelslug', 'Flintray', 'Ashseed', 'Glowbit', 'Dustwasp', 'Darkape', 'Jetsquid',
    'Westpony', 'Mistgear', 'Rustpuff', 'Croworca', 'Lakeram', 'Skytrout', 'Emberstag', 'Lynxlynx',
    'Wrenmink', 'Rookmoth', 'Neonslug', 'Solpuff', 'Rainfox', 'Dunepuff', 'Iceray', 'Oaklizard',
    'Frostseal', 'Swanvole', 'Limevole', 'Hazepuff', 'Steelcrab', 'Crowpike', 'Saltvole', 'Dawnfox',
    'Hazefish', 'Ironduck', 'Sagerat', 'Bytebee', 'Sandtoad', 'Rookyak', 'Steelpine', 'Plumbat',
    'Crowtrout', 'Lynxtick', 'Plumhawk', 'Voidfly', 'Crowcloud', 'Dustimp', 'Icefin', 'Coalquill',
    'Windseed', 'Fernbear', 'Hexhare', 'Leafape', 'Emberram', 'Stormibis', 'Zinclark', 'Kitemole',
    'Flintbolt', 'Jadecore', 'Stonemage', 'Starwren', 'Pixelhawk', 'Starram', 'Mossdog', 'Dustbit',
    'Firekoi', 'Sandcrab', 'Glowcode', 'Runedeer', 'Solboar', 'Kitewolf', 'Stonelark', 'Reedbee',
    'Fluxlion', 'Neonduck', 'Fernmole', 'Snowlark', 'Moonsnap', 'Dustviper', 'Wolfpony', 'Zincboar',
    'Lynxstag', 'Moonlark', 'Pixellark', 'Flintbug', 'Windfly', 'Lakefin', 'Hazesquid', 'Fluxbear',
    'Wavefox', 'Kiteimp', 'Pixelbear', 'Wrenfang', 'Jetbear', 'Coldmink', 'Thorntwig', 'Riftbug',
    'Saltwren', 'Riftdash', 'Duneyak', 'Solshark', 'Sagebear', 'Runeviper', 'Onyxvole', 'Frostfin',
    'Neonibis', 'Neonsquid', 'Kitepixie', 'Leaffish', 'Reedstag', 'Plumrook', 'Runefish', 'Rooknode',
    'Echochip', 'Oakmage', 'Limeibis', 'Glowarc', 'Suntoad', 'Graylark', 'Ghostdash', 'Dustpike',
    'Leafpony', 'Moonleaf', 'Rainpixie', 'Flintfern', 'Opalbit', 'Frostkey', 'Moonboar', 'Stonebird',
    'Ghosthive', 'Hexhawk', 'Ironsquid', 'Glowpuff', 'Blueyak', 'Grayseed', 'Wavequill', 'Emberboar',
    'Waveseal', 'Opalfern', 'Plumdove', 'Galeleaf', 'Frostbat', 'Sandfern', 'Limebee', 'Voidflame',
    'Neonbot', 'Waveshark', 'Hazejay', 'Graybit', 'Jetseal', 'Snowbot', 'Westlion', 'Glowape',
    'Kitelion', 'Novasnake', 'Jetlizard', 'Ghostduck', 'Skyseed', 'Pixelpine', 'Pineseed', 'Stormfang',
    'Snowwren', 'Crowdeer', 'Oakbee', 'Dustcore', 'Ashchip', 'Steelchip', 'Fogdeer', 'Thornlark',
    'Wrencode', 'Coldviper', 'Hexyak', 'Reedsnake', 'Jetcode', 'Dunelark', 'Echoshark', 'Suncloud',
    'Hextrout', 'Sandfang', 'Coldape', 'Rainfish', 'Lynxsquid', 'Rookseed', 'Fireant', 'Emberduck',
    'Runerat', 'Silkmole', 'Fluxgoat', 'Windcrab', 'Thornkoi', 'Riftape', 'Ashtick', 'Snowleaf',
    'Novaclaw', 'Novavole', 'Opaldash', 'Neondove', 'Ghostape', 'Starviper', 'Jadebear', 'Starclaw',
    'Dunesnake', 'Dustmole', 'Zincpuff', 'Riftseed', 'Darkfrog', 'Riftrat', 'Hexcrab', 'Onyxcloud',
]

class NickTest(User):
    wait_time = between(0.5, 2)

    def on_start(self):
        print("Starting")
        # Pass --host host:port or set host="127.0.0.1:6667"
        host_str = self.host or "127.0.0.1:6667"
        host, port = host_str.rsplit(":", 1)
        self.client = TcpClient(host, int(port), self.environment.events)
        try:
            self.client.connect()
            selected_nick += nicks[randint(1, len(nicks) - 1)]
            selected_user += nicks[randint(1, len(nicks) - 1)]
            self.send(f"User {selected_user} 0 {selected_user}\r\nNick {selected_nick}\r\n".encode())
        except Exception:
            pass

    def on_stop(self):
        print("Stopping")
        self.client.close()

    def send(self, msg):
        self.client.send_and_recv(msg)

    @task
    def set_nick(self):
        nick_parts = randint(1, 3)
        selected_nick = ""
        for _ in range(nick_parts):
            selected_nick += nicks[randint(1, len(nicks) - 1)]

        print(f"Setting nick to {selected_nick}")
        self.send(f"Nick {selected_nick}\r\n".encode())