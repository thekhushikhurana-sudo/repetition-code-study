// set up the qubits: d data qubits hold the bit and a d-1 checker
// qubits are between them(data checker data checker and so on)

//store the bit eg: if we store 1 just flip every data qubit
// since qubits start at 0 we dont need to store those since those dont ened anything

//add noise by making it so that each each qubit has a chance of being flipped
//with a probability of p. (i dont know if we should chose the probability ourselves
// or if we should lt it chose by random,)

//Based on the paper we can split the checks in two rounds

// for the first round each data qubit can checked with a CNOT

// for the second check we can use CNOT from each data qubit to the checker before it

//after both of the rounds measure all the qubits data and checkers(not just the checkers, false info will be given out if i do)

//decoding: runt he whole things multuple times for a known stored bit and 
//see how many times it pops up. If its more than half the time we can say it works


namespace Decoder {
    open Microsoft.Quantum.Canon;
    open Microsoft.Quantum.Intrinsic;
    open Microsoft.Quantum.Math;
    open Microsoft.Quantum.Measurement;
    open Microsoft.Quantum.Random;
    open Microsoft.Quantum.Convert;

    operation AddNoise(qubits : Qubit[], p : Double) : Unit {
        for q in qubits {
            let roll = DrawRandomDouble(0.0,1.0);
            if (roll < p) {
                X(q);
            }
        }
    }

    operation RunRepetitions(bit : Int, d : Int, p : Double) : Result[] {

        use qubits = Qubit[2 * d-1];
        if (bit == 1) {
            for i in 0..2..2 * d-2 {
                X(qubits[i]);
            }
        }
        AddNoise(qubits, p);
        for i in 0..2..2 * d-4 {
            CNOT(qubits[i], qubits[i+1]);


        }
        for i in 2..2..2 * d-2 {
            CNOT(qubits[i], qubits[i-1]);
        }
        AddNoise(qubits, p);
        mutable results = [Zero, size = 2 * d -1];
        for i in 0..2 * d-2 {
            set results w/=i <- M(qubits[i]);
        }
        ResetAll(qubits);
        return results;
    }
    
    operation AllShots(bit : Int, d : Int, p: Double, shots : Int) : (Result[]) [] {
        mutable allResults = [[Zero, size = 2 * d - 1], size = shots];
        for s in 0 .. shots - 1 {
            set allResults w/= s <- RunRepetitions(bit, d, p);

        }
        return allResults;
    }
}