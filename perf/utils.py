from locust.exception import RescheduleTaskImmediately
from random import randint

words = [
    'a', 'agentic', 'alice', 'amazing', 'amber', 'an', 'ancient', 'ant',
    'ape', 'apple', 'april', 'arc', 'archive', 'arctic', 'arena', 'around',
    'ash', 'atlas', 'autumn', 'azure', 'banana', 'barn', 'bart', 'bat',
    'bay', 'beacon', 'beam', 'bear', 'bee', 'beside', 'best', 'between',
    'bird', 'bit', 'black', 'bloom', 'blue', 'boar', 'bob', 'bolt',
    'bot', 'brass', 'bridge', 'bright', 'broken', 'bronze', 'brook', 'bug',
    'build', 'byte', 'calm', 'camp', 'candy', 'canyon', 'car', 'cat',
    'cave', 'cedar', 'chair', 'cherry', 'chip', 'circle', 'claw', 'cliff',
    'cloud', 'coal', 'coast', 'cobalt', 'code', 'cold', 'comet', 'cool',
    'coral', 'core', 'cosmic', 'cove', 'cow', 'crab', 'create', 'creek',
    'crimson', 'crow', 'crown', 'crystal', 'dark', 'dash', 'dawn', 'deep',
    'deer', 'den', 'desert', 'dock', 'dog', 'door', 'dove', 'drake',
    'dream', 'duck', 'dune', 'dusk', 'dust', 'dusty', 'echo', 'edge',
    'eel', 'elk', 'ember', 'emerald', 'emmy', 'faint', 'fallen', 'fang',
    'fern', 'field', 'fin', 'fire', 'fish', 'flame', 'flint', 'floral',
    'flux', 'fly', 'fog', 'forest', 'forge', 'fox', 'frog', 'frost',
    'frozen', 'fully', 'gale', 'gate', 'gear', 'ghost', 'glade', 'glass',
    'glow', 'goat', 'gold', 'granite', 'gray', 'greatest', 'green', 'grey',
    'grove', 'guild', 'harbor', 'hare', 'haven', 'hawk', 'haze', 'hex',
    'hidden', 'hill', 'hive', 'hollow', 'horse', 'house', 'ibis', 'ice',
    'imp', 'in', 'indigo', 'iron', 'isle', 'ivory', 'jacob', 'jade',
    'jake', 'jay', 'jet', 'joe', 'john', 'join', 'justin', 'key',
    'kite', 'koi', 'lab', 'lake', 'lame', 'lamp', 'lane', 'lark',
    'leaf', 'light', 'lime', 'link', 'lion', 'lizard', 'lodge', 'loop',
    'lunar', 'lynx', 'mage', 'maple', 'marry', 'marsh', 'mesa', 'mill',
    'mink', 'mist', 'mole', 'moon', 'moss', 'moth', 'mountain', 'movie',
    'music', 'near', 'neon', 'nest', 'night', 'noble', 'node', 'north',
    'nova', 'oak', 'oasis', 'obsidian', 'ocean', 'olive', 'onyx', 'opal',
    'orbit', 'orca', 'our', 'owen', 'owl', 'pale', 'path', 'peak',
    'pearl', 'peter', 'pier', 'pike', 'pine', 'pink', 'pixel', 'pixie',
    'plum', 'polar', 'pony', 'pool', 'port', 'puff', 'pulse', 'quiet',
    'quill', 'rad', 'rain', 'ram', 'rat', 'raven', 'ray', 'red',
    'reed', 'reef', 'ridge', 'rift', 'ring', 'rise', 'river', 'road',
    'rock', 'rook', 'root', 'rose', 'route', 'royal', 'ruby', 'rune',
    'rust', 'sable', 'sage', 'sail', 'sally', 'salt', 'sand', 'scarlet',
    'scope', 'seal', 'seed', 'shadow', 'shark', 'shore', 'show', 'signal',
    'silk', 'silly', 'silver', 'sky', 'slate', 'slug', 'snake', 'snap',
    'snow', 'sol', 'solar', 'south', 'spark', 'spire', 'spring', 'squid',
    'stack', 'stag', 'star', 'station', 'steel', 'steve', 'stone', 'storm',
    'stream', 'sue', 'summer', 'summit', 'sun', 'swan', 'sweet', 'swift',
    'syrup', 'teal', 'test', 'the', 'thorn', 'thunder', 'tick', 'tide',
    'toad', 'trail', 'tree', 'trout', 'twig', 'twilight', 'vale', 'vase',
    'vault', 'velvet', 'violet', 'viper', 'void', 'vole', 'wasp', 'water',
    'wave', 'well', 'west', 'white', 'wild', 'wind', 'window', 'wing',
    'winter', 'wolf', 'wood', 'worst', 'wren', 'yak', 'yard', 'zinc',
    'zone', 'acorn', 'alpine', 'anchor', 'anvil', 'apex',
    'arrow', 'aster', 'aurora', 'avalanche', 'bamboo',
    'barrel', 'basil', 'birch', 'blade', 'blaze',
    'blizzard', 'blossom', 'boulder', 'breeze', 'bubble',
    'cactus', 'candle', 'canvas', 'castle', 'cavern',
    'chasm', 'cinder', 'citadel', 'clover', 'cometary',
    'copper', 'cosmos', 'crater', 'cypress', 'dagger',
    'delta', 'diamond', 'drift', 'eagle', 'earth',
    'eclipse', 'engine', 'falcon', 'feather', 'fennel',
    'fjord', 'flash', 'flintlock', 'fountain', 'galaxy',
    'garden', 'geyser', 'glacier', 'goblin', 'gorge',
    'grass', 'griffin', 'hammer', 'heather', 'heron',
    'horizon', 'hunter', 'inferno', 'iris', 'island',
    'jasmine', 'jungle', 'juniper', 'lantern', 'laurel',
    'lavender', 'lotus', 'marble', 'meadow', 'meteor',
    'mint', 'mirror', 'nebula', 'nectar', 'orchid',
    'otter', 'panther', 'petal', 'phoenix', 'prism',
    'quartz', 'rabbit', 'raptor', 'ripple', 'saffron',
    'silverfish', 'slatewood', 'spruce', 'tangent', 'tempest',
    'tiger', 'topaz', 'torrent', 'willow', 'zephyr'
]

popular_channels = [
    '#snow-bird', '#fire-panda', '#swe-rage', '#party-hard'
]

def generate_nick():
    nick = ''
    for _ in range(randint(1, 3)):
        nick += words[randint(0, len(words) - 1)]

    nick.capitalize()
    return nick

def generate_user():
    user = ''
    for _ in range(randint(1, 2)):
        user += words[randint(0, len(words) - 1)]

    user.capitalize()
    return user

def generate_channel():
    channel = '#'
    channel_parts = randint(1, 3)
    for i in range(channel_parts):
        channel += words[randint(0, len(words) - 1)]

        if i != channel_parts - 1:
            channel += '-'

    return channel

def get_popular_channel():
    return popular_channels[randint(0, len(popular_channels) - 1)]

def generate_message(word_count):
    message = ''
    for i in range(word_count):
        message += words[randint(0, len(words) - 1)]

        if i != word_count - 1:
            message += ' '

    return message

def validate_login(response: str):
    if response == None or "431" in response or "432" in response or "433" in response or "436" in response or "462" in response:
        raise RescheduleTaskImmediately()