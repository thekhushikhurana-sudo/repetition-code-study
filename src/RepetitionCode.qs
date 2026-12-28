namespace Repetition {
    open Microsoft.Quantum.Intrinsic;
    open Microsoft.Quantum.Measurement;
    open Microsoft.Quantum.Convert;
    open Microsoft.Quantum.Math;

    // 15-qubit repetition code (distance 8)
    // mostly following the paper + decodoku notebook

    // qubit layout is kind of annoying
    function GetAddress(i : Int, offset : Int, sim : Bool) : Int {
        if sim {
            return 2 * i + offset;
        } else {
            return (5 - 2 * i - offset) % 16;
        }
    }

    operation AddEncoding(reg : Qubit[], d : Int, bit : Bool) : Unit {
        if bit {
            // put a logical 1
            for i in 0..d-1 {
                X(reg[GetAddress(i, 0, true)]);
            }
            X(reg[Length(reg)-1]);  // also flip the reference qubit
        }
        // for 0 we just leave it, which is nice
    }

    operation AddError(qs : Qubit[], n : Int, simulator : Bool, logical : Int, delay : Int) : Unit {
        if simulator {
            let base = 0.058 * IntAsDouble(delay + 1);
            let codeNoise = logical == 1 ? base * 2.0 | base;

            // code qubits
            for i in 0..2..n-1 {
                Ry(codeNoise * PI(), qs[i]);
            }

            // ancilla qubits
            for i in 1..2..n-2 {
                Ry(base * PI(), qs[i]);
            }

            Ry(codeNoise * PI(), qs[n-1]);   // reference qubit
        } else {
            // on hardware we just wait
            for _ in 1..delay {
                for j in 0..n-1 {
                    I(qs[j]);
                }
            }
        }
    }

    operation AddCnot(qs : Qubit[], control : Int, target : Int) : Unit {
        CNOT(qs[control], qs[target]);
    }

    operation AddMeasurement(reg : Qubit[]) : Bool[] {
        return ResultArrayAsBoolArray(MResetEachZ(reg));
    }

    // main run with noise
    operation RunRepetition(bit : Int, d : Int, delay : Int) : Bool[] {
        let base = 0.058 * IntAsDouble(delay + 1);
        return RunWithNoise(bit, d, bit == 1 ? base * 2.0 | base, base);
    }

    // Rotation angles are fractions of pi, not flip probabilities.
    operation RotateRegister(qs : Qubit[], data : Double, ancilla : Double) : Unit {
        for i in 0..Length(qs)-1 {
            let angle = (i % 2 == 0 or i == Length(qs)-1) ? data | ancilla;
            Ry(angle * PI(), qs[i]);
        }
    }

    operation RunWithNoise(bit : Int, d : Int, data : Double, ancilla : Double) : Bool[] {
        let n = 2 * d;
        use q = Qubit[n];

        PrepareRound(q, bit, d, data, ancilla);
        return AddMeasurement(q);
    }

    // Stop before measurement so repeated shots can share the same state.
    operation PrepareRound(q : Qubit[], bit : Int, d : Int, data : Double, ancilla : Double) : Unit {
        AddEncoding(q, d, bit == 1);
        RotateRegister(q, data, ancilla);

        for i in 0..d-2 {
            AddCnot(q, GetAddress(i, 0, true), GetAddress(i, 1, true));
        }
        RotateRegister(q, data, ancilla);

        for i in 1..d-1 {
            AddCnot(q, GetAddress(i, 0, true), GetAddress(i, -1, true));
        }
        RotateRegister(q, data, ancilla);

    }

    operation SampleRounds(bit : Int, d : Int, data : Double, ancilla : Double, count : Int) : Bool[][] {
        mutable rows = [];
        for _ in 1..count {
            set rows += [RunWithNoise(bit, d, data, ancilla)];
        }
        return rows;
    }

    // version without noise, for testing with manual errors
    operation RunRound(d : Int, bit : Bool, errorIndex : Int) : (Result[], Result) {
        let n = 2 * d;
        use q = Qubit[n];

        AddEncoding(q, d, bit);

        if errorIndex >= 0 {
            X(q[GetAddress(errorIndex, 0, true)]);
        }

        for i in 0..d-2 {
            AddCnot(q, GetAddress(i, 0, true), GetAddress(i, 1, true));
        }

        for i in 1..d-1 {
            AddCnot(q, GetAddress(i, 0, true), GetAddress(i, -1, true));
        }

        let results = MResetEachZ(q);
        return (results[0..n-2], results[n-1]);  // code+ancillas , reference
    }
}
