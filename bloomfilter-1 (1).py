# Benjamin Leonard #
import math
import hashlib # for hashing algorithms
from bitarray import bitarray

class BloomFilter:
    def __init__(self, cap, fpRate):
        self.cap = cap # capacity
        self.fpRate = fpRate # false positve rate

        self.arraySize = self._get_size(self.cap, self.fpRate)
        print(f"arraySize: {self.arraySize}")
        self.numHashes = self._get_hash_count(self.arraySize, self.cap)
        print(f"numHashes: {self.numHashes}")

        # laod bit array with 0
        self.bitArray = bitarray(self.arraySize)
        self.bitArray.setall(0)

        self.hashFunctions = []

        for i in range(self.numHashes):
            self.hashFunctions.append(self._create_hash_function(i))

    @staticmethod
    def _get_size(input_cap, input_fpRate):
        m = -1 * (input_cap * math.log(input_fpRate)) / (math.log(2) ** 2)
        return int(math.ceil(m))

    @staticmethod
    def _get_hash_count(m, input_cap):
        k = (m / input_cap) * math.log(2)
        return int(math.ceil(k))

    def _create_hash_function(self, setSeed):
        # using sha256
        # ide didn't like name input -> hash_input
        def hash_function(hash_input):
            temp = hash_input.encode('utf-8') + str(setSeed).encode('utf-8')
            hash1 = int(hashlib.sha256(temp + str(setSeed).encode('utf-8')).hexdigest(), 16)
            hash2 = int(hashlib.sha256(temp + str(setSeed + 1).encode('utf-8')).hexdigest(), 16)
            return (hash1 + hash2 * setSeed) % self.arraySize
        return hash_function

    def add_data(self, data):
        for hash_function in self.hashFunctions:
            i = hash_function(data)
            self.bitArray[i] = 1

    def check_data(self, data):
        for hash_function in self.hashFunctions:
            i = hash_function(data)
            if self.bitArray[i] == False:
                return False
        return True

################################
def load_data(input_filename):
    data = set()

    try:
        with open(input_filename, 'r', encoding='latin-1') as file:
            for eachLine in file:
                data.add(eachLine.strip())
    except FileNotFoundError:
        print(f"Error: Could not open {input_filename}")
        exit()

    return data

################################
def main():
    rockyou_size = 14_344_391 # i scrolled to the end of rockyou.txt, # of lines
    fp_probability = 0.001 # 1/1000

    bloomFilter = BloomFilter(rockyou_size, fp_probability)

    print(f"Starting loading {rockyou_size} lines of input.")
    rockyou_data = load_data('rockyou.txt')

    for eachLine in rockyou_data:
        bloomFilter.add_data(eachLine)

    print(f"Finished loading {len(rockyou_data)} lines of input.")

    dictionary_data = load_data('dictionary.txt')
    #dictionary_data = load_data('sample_input.txt')

    print(f"Finished loading {len(dictionary_data)} lines of input.")

    # now for stats
    true_pos = 0
    true_neg = 0
    false_pos = 0
    false_neg = 0

    for eachLine in dictionary_data:
        inUse = bloomFilter.check_data(eachLine)
        if inUse:
            print(f"maybe")
        else:
            print(f"no")

        inInput = eachLine in rockyou_data

        if inUse and inInput:
            true_pos += 1
        elif inUse and not inInput:
            false_pos += 1
        elif not inUse and not inInput:
            true_neg += 1
        elif not inUse and inInput:
            false_neg += 1

    print(f"\n") # for space between results and stats
    total = true_pos + true_neg + false_pos + false_neg
    print(f"Stats:")
    print(f"True Positives: {true_pos} ({(true_pos / total) * 100}%)")
    print(f"True Negatives: {true_neg} ({(true_neg / total) * 100}%)")
    print(f"False Positives: {false_pos} ({(false_pos / total) * 100}%)")
    print(f"False Negatives: {false_neg} ({(false_neg / total) * 100}%)")

    print(f"Actual False Positive Rate: {false_pos / total}")

if __name__ == "__main__":
    main()