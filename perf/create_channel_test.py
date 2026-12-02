from utils import nicks
from tcp_user import TcpClient
from locust import User, task, between
from random import randint

channel_names = [
    '#pink-mill', '#jade-orbit', '#black-vale', '#storm-forge', '#lake-camp',
    '#jade-port', '#neon-dock', '#dusty-spring', '#red-road', '#royal-leaf',
    '#white-yard', '#crystal-core', '#thunder-flame', '#amber-core', '#calm-orbit',
    '#red-edge', '#rain-cove', '#winter-pine', '#red-cliff', '#indigo-marsh',
    '#solar-ring', '#blue-brook', '#calm-rock', '#sand-cliff', '#cobalt-canyon',
    '#raven-coast', '#thunder-beam', '#summer-sky', '#blue-shore', '#red-pool',
    '#fog-comet', '#dusk-harbor', '#crimson-marsh', '#brass-grove', '#iron-sky',
    '#rain-archive', '#salt-rose', '#red-flame', '#polar-hill', '#cosmic-mill',
    '#white-stone', '#echo-stack', '#salt-sky', '#arctic-station', '#rain-link',
    '#fern-stone', '#rain-yard', '#cedar-arc', '#twilight-snow', '#swift-comet',
    '#rain-loop', '#rain-route', '#ivory-node', '#emerald-cove', '#silver-core',
    '#green-coast', '#scarlet-sail', '#sable-fox', '#moon-arena', '#solar-pool',
    '#iron-hill', '#oak-scope', '#teal-camp', '#sun-lodge', '#coral-link',
    '#storm-route', '#wolf-stone', '#mist-port', '#ash-haven', '#cosmic-pulse',
    '#swift-guild', '#jade-spring', '#desert-yard', '#white-arc', '#gold-brook',
    '#silver-harbor', '#rust-bay', '#black-scope', '#forest-bird', '#cherry-pine',
    '#quiet-guild', '#coral-code', '#fern-snow', '#wolf-haven', '#red-node',
    '#sun-route', '#rose-spring', '#autumn-ring', '#pink-route', '#silver-echo',
    '#bright-echo', '#salt-loop', '#pink-bloom', '#quiet-pool', '#sky-den',
    '#azure-peak', '#red-ring', '#cloud-mesa', '#fern-pool', '#teal-code',
    '#desert-star', '#dawn-pool', '#green-hawk', '#dusty-arc', '#ice-shore',
    '#shadow-ring', '#olive-reef', '#pale-station', '#bronze-beam', '#silver-isle',
    '#cedar-mill', '#noble-flame', '#emerald-code', '#thunder-lake', '#granite-coast',
    '#sun-beam', '#ancient-flame', '#tide-wing', '#moss-snow', '#brass-zone',
    '#scarlet-comet', '#sun-path', '#tide-archive', '#grey-comet', '#jade-snow',
    '#moon-peak', '#ivory-haven', '#flame-vale', '#teal-echo', '#glass-well',
    '#broken-code', '#dark-vale', '#star-orbit', '#desert-pulse', '#obsidian-archive',
    '#dusk-rock', '#bright-isle', '#autumn-spark', '#calm-harbor', '#oak-camp',
    '#sun-echo', '#green-camp', '#star-snow', '#thunder-gate', '#velvet-echo',
    '#cherry-harbor', '#solar-oasis', '#wild-light', '#steel-marsh', '#fern-bridge',
    '#glass-signal', '#moss-echo', '#gold-marsh', '#cedar-marsh', '#raven-isle',
    '#storm-port', '#cloud-link', '#salt-bridge', '#broken-node', '#ice-zone',
    '#fog-leaf', '#cedar-spire', '#royal-field', '#sand-route', '#jade-vault',
    '#wild-bay', '#desert-code', '#salt-rune', '#neon-ridge', '#arctic-lodge',
    '#dusty-stone', '#ember-wing', '#ivory-stone', '#autumn-lab', '#fallen-arena',
    '#sun-ring', '#flame-arena', '#olive-brook', '#red-link', '#deep-den',
    '#steel-leaf', '#fern-crown', '#pink-pine', '#moon-rose', '#neon-snow',
    '#jade-loop', '#ember-code', '#black-lab', '#fire-stone', '#glass-isle',
    '#cosmic-haven', '#moon-pine', '#maple-stone', '#jade-dock', '#crystal-dune',
    '#storm-star', '#hidden-harbor', '#amber-crown', '#noble-vault', '#amber-fox',
    '#stone-node', '#salt-cave', '#floral-spring', '#rain-trail', '#cherry-scope',
    '#dark-path', '#ancient-cave', '#emerald-bloom', '#sky-zone', '#maple-stack',
    '#violet-crown', '#shadow-fox', '#echo-edge', '#pearl-hawk', '#obsidian-edge',
    '#blue-bloom', '#rust-signal', '#shadow-beam', '#swift-spire', '#ash-star',
    '#fire-cave', '#indigo-lab', '#olive-peak', '#ocean-road', '#winter-dune',
    '#night-loop', '#cold-root', '#cloud-arc', '#thunder-peak', '#solar-wave',
    '#teal-loop', '#ivory-road', '#scarlet-guild', '#lake-circle', '#stone-dune',
    '#cobalt-coast', '#floral-crown', '#storm-flame', '#noble-spire', '#shadow-oasis',
    '#lunar-path', '#calm-wave', '#crystal-sky', '#raven-stone', '#olive-isle',
    '#teal-stack', '#storm-stone', '#ash-path', '#echo-guild', '#green-wood',
    '#slate-fox', '#jade-camp', '#polar-leaf', '#maple-crown', '#steel-ember',
    '#broken-grove', '#steel-haven', '#raven-wave', '#bright-tide', '#stone-stream',
    '#south-dream', '#broken-harbor', '#ash-leaf', '#ash-rise', '#royal-station',
    '#pine-path', '#pink-lab', '#hollow-owl', '#dusk-crown', '#south-ring',
    '#lake-mill', '#green-atlas', '#snow-dream', '#emerald-glade', '#hollow-spring',
    '#cobalt-mesa', '#frozen-snow', '#moss-canyon', '#opal-leaf', '#dusty-trail',
    '#river-atlas', '#lunar-edge', '#granite-archive', '#slate-bird', '#red-lodge',
    '#bright-rock', '#cobalt-yard', '#azure-flame', '#sun-trail', '#rust-marsh',
    '#blue-field', '#deep-dream', '#brass-route', '#floral-rose', '#mist-route',
    '#jade-comet', '#azure-spring', '#olive-star', '#green-node', '#white-stream',
    '#green-route', '#scarlet-tide', '#gold-harbor', '#sand-loop', '#fog-pine',
    '#dusty-snow', '#cloud-crown', '#broken-hill', '#indigo-dune', '#pale-pulse',
    '#blue-grove', '#red-nest', '#snow-cave', '#thunder-frost', '#violet-coast',
    '#brass-link', '#bronze-wave', '#raven-crown', '#calm-tide', '#grey-vault',
    '#ruby-port', '#winter-rock', '#river-wave', '#moss-comet', '#night-stack',
    '#pearl-well', '#autumn-marsh', '#white-harbor', '#white-edge', '#sun-stream',
    '#autumn-trail', '#steel-spark', '#ocean-light', '#floral-gate', '#arctic-path',
    '#tide-bay', '#lunar-pulse', '#twilight-bay', '#brass-vale', '#cedar-pulse',
    '#pearl-stack', '#red-circle', '#arctic-gate', '#slate-cliff', '#rose-wood',
    '#amber-wood', '#flame-owl', '#noble-stream', '#floral-isle', '#sable-bridge',
    '#steel-wood', '#cosmic-beacon', '#cobalt-sail', '#cloud-pool', '#broken-ridge',
    '#brass-wing', '#granite-guild', '#deep-lake', '#sable-lodge', '#night-core',
    '#ember-dream', '#violet-ember', '#pearl-orbit', '#rose-owl', '#ghost-route',
    '#indigo-hill', '#shadow-rock', '#iron-port', '#glass-star', '#sable-camp',
    '#lunar-hill', '#cloud-shore', '#violet-comet', '#granite-loop', '#snow-lab',
    '#star-coast', '#raven-nest', '#opal-link', '#crystal-bloom', '#fog-gate',
    '#swift-route', '#rust-fin', '#south-hill', '#steel-cave', '#green-mesa',
    '#noble-pool', '#red-arena', '#maple-summit', '#frost-hawk', '#violet-canyon',
    '#granite-pool', '#cherry-wood', '#crystal-spring', '#black-frost', '#ancient-core',
    '#autumn-code', '#desert-beacon', '#cosmic-bloom', '#pine-lake', '#quiet-ember',
    '#pine-brook', '#solar-beam', '#dark-lake', '#oak-creek', '#brass-forge',
    '#velvet-orbit', '#snow-ember', '#fallen-brook', '#raven-ridge', '#cherry-sky',
    '#rose-pool', '#ghost-vault', '#echo-gate', '#white-beam', '#stone-lane',
    '#blue-light', '#dark-pool', '#cloud-spring', '#faint-harbor', '#black-gate',
    '#dusty-fox', '#pearl-brook', '#pine-shore', '#mist-stream', '#echo-wing',
    '#mist-fin', '#dark-bay', '#floral-well', '#calm-flame', '#royal-peak',
    '#oak-wave', '#bright-port', '#cherry-grove', '#lunar-bloom', '#autumn-rise',
    '#ancient-echo', '#floral-rune', '#scarlet-stream', '#rust-ridge', '#shadow-field',
    '#velvet-haven', '#brass-stone', '#dusk-root', '#ghost-hive', '#pale-echo',
    '#raven-rise', '#rust-lake', '#pale-dock', '#hidden-camp', '#bright-wave',
    '#calm-edge', '#pink-owl', '#river-owl', '#pine-comet', '#swift-circle',
    '#indigo-hive', '#floral-dream', '#dawn-beacon', '#cosmic-canyon', '#ember-harbor',
    '#bronze-grove', '#ocean-star', '#crystal-circle', '#pine-hive', '#hollow-loop',
    '#hidden-circle', '#neon-bird', '#deep-bridge', '#glass-cove', '#summer-vault',
    '#granite-node', '#desert-haven', '#cold-peak', '#storm-atlas', '#salt-lodge',
    '#lake-stream', '#teal-shore', '#amber-code', '#star-flame', '#flame-station',
    '#obsidian-guild', '#forest-edge', '#ghost-lake', '#sable-port', '#opal-shore',
    '#red-canyon', '#ghost-guild', '#velvet-stone', '#slate-wood', '#azure-light',
    '#dusk-camp', '#rain-port', '#fire-field', '#frost-hive', '#cosmic-cliff',
    '#lake-canyon', '#twilight-beam', '#granite-bird', '#autumn-loop', '#brass-coast',
    '#opal-bloom', '#faint-beam', '#ivory-star', '#north-loop', '#dawn-path',
    '#blue-mill', '#snow-beacon', '#iron-isle', '#red-guild', '#indigo-trail',
    '#night-peak', '#royal-dock', '#night-forge', '#tide-grove', '#rose-tide',
    '#bright-lab', '#ghost-station', '#cedar-oasis', '#coral-station', '#wild-hill',
    '#moss-path', '#tide-pier', '#mist-lodge', '#ice-lake', '#tide-ring',
    '#dark-wood', '#arctic-pine', '#frozen-arena', '#teal-glade', '#bronze-wing',
    '#jade-lake', '#silver-edge', '#white-canyon', '#slate-lake', '#ash-comet',
    '#grey-brook', '#desert-circle', '#red-cove', '#azure-fin', '#iron-wave',
    '#cedar-hill', '#dusk-field', '#opal-signal', '#dark-grove', '#star-marsh',
    '#twilight-fin', '#pale-glade', '#faint-haven', '#hidden-dream', '#dusty-field',
    '#dusk-station', '#hidden-haven', '#polar-yard', '#flame-node', '#shadow-reef',
    '#bronze-light', '#hollow-stream', '#flame-mill', '#stone-pulse', '#polar-link',
    '#winter-fox', '#obsidian-pine', '#ruby-mesa', '#tide-creek', '#coral-path',
    '#pearl-road', '#rust-stone', '#frost-ridge', '#desert-forge', '#crystal-pine',
    '#cedar-glade', '#cobalt-pulse', '#broken-owl', '#white-lake', '#cold-hill',
    '#lunar-grove', '#rain-peak', '#mist-signal', '#wild-isle', '#violet-ring',
    '#lunar-comet', '#cedar-dream', '#cobalt-arena', '#night-beam', '#fern-pine',
    '#cedar-route', '#violet-link', '#granite-haven', '#white-cliff', '#quiet-brook',
    '#hidden-archive', '#onyx-spark', '#steel-hawk', '#faint-coast', '#cherry-rock',
    '#granite-beam', '#dusk-road', '#night-crown', '#cedar-wing', '#emerald-rune',
    '#quiet-bay', '#bronze-rose', '#coral-tide', '#summer-vale', '#tide-den',
    '#gold-bay', '#ash-spring', '#north-atlas', '#swift-field', '#sun-spire',
    '#silver-beam', '#flame-bloom', '#teal-beacon', '#north-well', '#south-wave',
    '#cobalt-route', '#winter-bird', '#grey-harbor', '#noble-ring', '#white-sail',
    '#solar-sail', '#snow-mill', '#faint-glade', '#black-grove', '#faint-code',
    '#maple-circle', '#desert-core', '#fog-lab', '#indigo-signal', '#cedar-wave',
    '#fog-sky', '#rust-edge', '#noble-leaf', '#calm-ember', '#hollow-code',
    '#thunder-arc', '#white-link', '#velvet-road', '#sand-tree', '#cedar-hawk',
    '#forest-arc', '#sable-dune', '#white-haven', '#quiet-bird', '#star-edge',
    '#cold-tide', '#lunar-loop', '#cherry-mesa', '#moon-fin', '#flame-spring',
    '#storm-cove', '#velvet-glade', '#black-zone', '#floral-wood', '#night-port',
    '#pine-coast', '#polar-fin', '#silver-orbit', '#rose-port', '#sky-wave',
    '#sable-sky', '#pale-bloom', '#deep-lab', '#dawn-isle', '#azure-hawk',
    '#maple-dream', '#broken-archive', '#cold-frost', '#pale-brook', '#echo-cliff',
    '#fern-summit', '#teal-arena', '#dawn-link', '#winter-dream', '#crimson-pulse',
    '#glass-nest', '#polar-node', '#stone-isle', '#night-bay', '#twilight-rose',
    '#oak-summit', '#fire-rune', '#ash-road', '#fog-mill', '#amber-den',
    '#maple-rune', '#broken-yard', '#calm-reef', '#raven-circle', '#silver-spark',
    '#ancient-glade', '#calm-grove', '#iron-tree', '#ancient-ring', '#bronze-ember',
    '#black-owl', '#glass-yard', '#ruby-wing', '#maple-lake', '#pine-mesa',
    '#pearl-beam', '#shadow-summit', '#crimson-snow', '#river-gate', '#sky-pier',
    '#desert-stream', '#red-bloom', '#river-node', '#cobalt-creek', '#azure-fox',
    '#faint-oasis', '#glass-stone', '#noble-rose', '#salt-link', '#moon-light',
    '#ember-nest', '#salt-ring', '#deep-tree', '#frozen-comet', '#violet-atlas',
    '#sable-tide', '#desert-frost', '#wolf-gate', '#night-path', '#north-dock',
    '#echo-orbit', '#slate-dock', '#oak-orbit', '#raven-signal', '#crystal-snow',
    '#desert-sky', '#salt-route', '#snow-vault', '#indigo-port', '#crystal-route',
    '#steel-pier', '#glass-field', '#south-orbit', '#gold-spring', '#obsidian-fin',
    '#teal-dream', '#pine-fox', '#crystal-edge', '#quiet-dream', '#neon-link',
    '#cloud-cliff', '#cherry-station', '#violet-core', '#swift-rock', '#echo-stone',
    '#crimson-haven', '#cold-archive', '#royal-pulse', '#ice-fox', '#arctic-summit',
    '#snow-yard', '#wolf-pine', '#faint-crown', '#wolf-rise', '#noble-road',
    '#iron-lake', '#velvet-fin', '#hollow-den', '#azure-owl', '#coral-pool',
    '#swift-cliff', '#dawn-dock', '#twilight-pulse', '#desert-grove', '#star-rose',
    '#rain-echo', '#cherry-well', '#olive-road', '#velvet-tree', '#stone-stack',
    '#hidden-leaf', '#azure-isle', '#dusk-bay', '#dawn-atlas', '#desert-cliff',
    '#ember-scope', '#sky-stone', '#tide-cove', '#black-bloom', '#fern-wood',
    '#emerald-canyon', '#granite-stack', '#flame-lake', '#lake-dune', '#coral-bridge',
    '#faint-bay', '#winter-snow', '#royal-loop', '#ghost-pool', '#lunar-vault',
    '#ivory-hive', '#bright-bridge', '#onyx-canyon', '#ivory-station', '#calm-loop',
    '#black-spring', '#ancient-zone', '#thunder-den', '#cedar-summit', '#bronze-spring',
    '#gold-ember', '#moon-dream', '#dark-station', '#emerald-snow', '#ice-edge',
    '#flame-sail', '#shadow-signal', '#royal-ember', '#onyx-port', '#jade-vale',
    '#mist-stack', '#pearl-station', '#forest-ring', '#raven-rock', '#slate-isle',
    '#royal-oasis', '#wolf-canyon', '#emerald-summit', '#rose-harbor', '#solar-shore',
    '#desert-guild', '#river-brook', '#dusty-mill', '#solar-arena', '#moss-reef',
    '#deep-arc', '#azure-path', '#mist-beam', '#azure-marsh', '#rust-dune',
    '#deep-summit', '#forest-route', '#azure-signal', '#oak-road', '#slate-arc',
    '#onyx-fin', '#grey-rise', '#violet-flame', '#lunar-canyon', '#hollow-vale',
    '#rust-code', '#faint-bloom', '#deep-tide', '#pale-cave', '#amber-sky',
    '#calm-wood', '#noble-brook', '#fire-pool', '#fire-beacon', '#coral-sail',
    '#iron-summit', '#hollow-isle', '#sun-coast', '#shadow-owl', '#tide-lane',
    '#ivory-isle', '#desert-hawk', '#twilight-signal', '#tide-fin', '#fog-field',
    '#autumn-port', '#cosmic-cave', '#floral-loop', '#azure-rune', '#hollow-frost',
    '#summer-spring', '#twilight-tree', '#ghost-tide', '#wild-rise', '#bronze-road',
    '#quiet-code', '#iron-ember', '#ember-dock', '#echo-pool', '#dusk-lane',
    '#desert-nest', '#arctic-spring', '#fire-cliff', '#forest-rose', '#fern-sky',
    '#fire-glade', '#ice-well', '#winter-rise', '#cloud-trail', '#maple-ridge',
    '#snow-wave', '#violet-mill', '#moon-canyon', '#arctic-owl', '#night-canyon',
    '#solar-rune', '#polar-arena', '#cloud-bird', '#lake-rune', '#wild-ring',
    '#dusk-well', '#arctic-mill', '#pink-peak', '#grey-gate', '#green-vault',
    '#stone-canyon', '#neon-summit', '#emerald-loop', '#raven-wood', '#scarlet-station',
    '#silver-hill', '#broken-link', '#slate-cove', '#river-scope', '#quiet-rock',
    '#hidden-rose', '#obsidian-pier', '#sable-beam', '#cloud-arena', '#olive-guild',
    '#black-circle', '#cobalt-beacon', '#iron-flame', '#summer-ring', '#forest-archive',
    '#pale-light', '#glass-leaf', '#rust-forge', '#stone-flame', '#night-beacon',
    '#pine-ring', '#grey-lab', '#pearl-cave', '#salt-vale', '#tide-rune',
    '#dusty-link', '#ghost-stone', '#shadow-stone', '#star-bird', '#cedar-coast',
    '#wild-lodge', '#fire-leaf', '#raven-sky', '#ocean-station', '#mist-pool',
    '#frozen-ember', '#royal-grove', '#lunar-scope', '#silver-flame', '#wolf-harbor',
    '#arctic-canyon', '#blue-guild', '#brass-haven', '#emerald-coast', '#ember-pool',
    '#night-ember', '#shadow-node', '#autumn-peak', '#quiet-rose', '#steel-gate',
    '#sable-wing', '#quiet-stone', '#velvet-core', '#cobalt-zone', '#floral-cave',
    '#broken-tree', '#forest-rock', '#granite-yard', '#granite-arc', '#hollow-stack',
    '#dusk-brook', '#ancient-oasis', '#arctic-sail', '#pale-rock', '#slate-port',
    '#wolf-pier', '#pink-camp', '#gold-wing', '#star-arc', '#violet-scope',
    '#night-orbit', '#tide-edge', '#cold-sail', '#dark-pine', '#iron-echo',
    '#forest-dream', '#ruby-tree', '#storm-edge', '#mist-arc', '#moss-coast',
    '#velvet-arc', '#oak-snow', '#rain-pier', '#bronze-route', '#jade-nest',
    '#amber-path', '#winter-lane', '#black-arena', '#grey-well', '#maple-code',
]

words = [
    "a", "an", "the", "best", "greatest",
    "amazing", "our", "join", "test", 'build',
    'create', 'apple', 'banana', 'fox', 'cat',
    'dog', 'movie', 'show', 'cool', 'rad', 'agentic',
    'silly', 'goat', 'horse', 'cow', 'barn', 'house',
    'music', 'bear', 'in', 'around', 'between', 'near',
    'stream', 'river', 'lake', 'ocean', 'water', 'syrup',
    'candy', 'fully', 'sweet', 'lame', 'worst', 'beside',
    'stone', 'rock', 'mountain', 'lamp', 'car', 'vase',
    'door', 'window', 'chair', 'green', 'blue', 'red'
]

class ChannelCreateTest(User):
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

    def send_and_wait(self, msg):
        self.client.send_and_recv(msg)

    def send(self, msg):
        self.client.send_no_wait(msg)

    @task
    def create_channel(self):
        selected_channel = channel_names[randint(1, len(channel_names) - 1)]
        selected_topic = ""

        for _ in range(randint(1, 3)):
            selected_topic += words[randint(1, len(words) - 1)] + " "

        print(f"Creating channel {selected_channel} with topic {selected_topic}")
        self.send_and_wait(f"JOIN {selected_channel}\r\nTOPIC {selected_channel} :{selected_topic}\r\n".encode())

        print(f"Leaving channel")
        self.send(f"PART {selected_channel} :{words[randint(1, len(words) - 1)]}\r\n".encode())