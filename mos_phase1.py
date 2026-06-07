#!/usr/bin/env python3
"""
MOS Phase-1 Simulator
Strictly implements MOS Phase-1: GD, PD, H instructions only.
"""

import sys

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MEMORY_SIZE   = 300
WORD_SIZE     = 4
CARD_WORDS    = 10
CARD_SIZE     = WORD_SIZE * CARD_WORDS   # 40 chars per data card
DEFAULT_TIME  = 100
DEFAULT_LINES = 50

# Controlled via --trace CLI flag; do not edit manually
TRACE_MODE = False


# ---------------------------------------------------------------------------
# Error codes
# ---------------------------------------------------------------------------

class ErrorCode:
    NONE                 = 0
    OUT_OF_BOUNDS        = 1
    INVALID_OPCODE       = 2
    TIME_LIMIT_EXCEEDED  = 3
    LINE_LIMIT_EXCEEDED  = 4
    NO_DATA              = 5
    INVALID_OPERAND      = 6
    ABNORMAL_TERMINATION = 7

    MESSAGES = {
        0: "Normal Termination",
        1: "Memory Address Out of Bounds",
        2: "Invalid Opcode",
        3: "Time Limit Exceeded",
        4: "Line Limit Exceeded",
        5: "No Data Available for GD",
        6: "Invalid Operand (Non-Numeric Address)",
        7: "Abnormal Termination",
    }

    @classmethod
    def message(cls, code):
        return cls.MESSAGES.get(code, "Unknown Error")


# ---------------------------------------------------------------------------
# Simulated machine
# ---------------------------------------------------------------------------

class Machine:
    def __init__(self):
        self.memory = ['    '] * MEMORY_SIZE
        self.PC  = 0
        self.IR  = ''
        self.MAR = 0
        self.MBR = ''
        self.TTC = 0
        self.LLC = 0

    def reset(self):
        self.memory = ['    '] * MEMORY_SIZE
        self.PC  = 0
        self.IR  = ''
        self.MAR = 0
        self.MBR = ''
        self.TTC = 0
        self.LLC = 0

    def read(self, addr):
        if not (0 <= addr < MEMORY_SIZE):
            raise IndexError(f"Address {addr} out of bounds")
        return self.memory[addr]

    def write(self, addr, value):
        if not (0 <= addr < MEMORY_SIZE):
            raise IndexError(f"Address {addr} out of bounds")
        self.memory[addr] = str(value).ljust(WORD_SIZE)[:WORD_SIZE]

    def used_memory_dump(self):
        """Print only memory words that are not blank."""
        used = [(i, self.memory[i]) for i in range(MEMORY_SIZE)
                if self.memory[i].strip() != '']
        if not used:
            print("  (no memory written)")
            return
        for addr, word in used:
            print(f"  [{addr:03d}]  {word!r}")


# ---------------------------------------------------------------------------
# Job descriptor
# ---------------------------------------------------------------------------

class Job:
    def __init__(self, job_id, time_limit, line_limit, instructions, data_cards):
        self.job_id       = job_id
        self.time_limit   = time_limit
        self.line_limit   = line_limit
        self.instructions = instructions
        self.data_cards   = list(data_cards)
        self.error_code   = ErrorCode.NONE


# ---------------------------------------------------------------------------
# Card reader
# ---------------------------------------------------------------------------

class CardReaderError(Exception):
    pass


class CardReader:
    """
    Parses a job deck into Job objects.
    Enforces strict $AMJ / $DTA / $END structure.
    Each instruction card must be exactly 4 characters.
    """

    def parse(self, lines):
        jobs      = []
        job_count = 0   # incremented to auto-generate IDs when $AMJ omits one
        cards = []
        for line in lines:
            s = line.rstrip('\n')
            if s.strip() == '' or s.startswith('#'):
                continue
            cards.append(s)

        i = 0
        while i < len(cards):
            line = cards[i]

            if not line.startswith('$AMJ'):
                if line.startswith('$'):
                    raise CardReaderError(f"Unexpected control card '{line}' — expected $AMJ")
                raise CardReaderError(f"Content '{line}' outside job block — expected $AMJ")

            parts = line.split()
            job_count += 1
            # Use explicit ID if provided, otherwise auto-generate J001, J002, ...
            if len(parts) > 1:
                job_id = parts[1]
            else:
                job_id = f'J{job_count:03d}'
            try:
                time_limit = int(parts[2]) if len(parts) > 2 else DEFAULT_TIME
                line_limit = int(parts[3]) if len(parts) > 3 else DEFAULT_LINES
            except ValueError:
                raise CardReaderError(f"$AMJ '{job_id}': time/line limits must be integers")
            i += 1

            # Collect instruction cards
            instructions = []
            found_dta    = False
            while i < len(cards):
                line = cards[i]
                if line.startswith('$DTA'):
                    found_dta = True
                    i += 1
                    break
                if line.startswith('$END'):
                    raise CardReaderError(f"Missing $DTA in job '{job_id}' — $END before $DTA")
                if line.startswith('$AMJ'):
                    raise CardReaderError(f"Missing $DTA/$END in job '{job_id}' — new $AMJ found")
                if len(line) != WORD_SIZE:
                    raise CardReaderError(
                        f"Invalid instruction '{line}' in job '{job_id}': "
                        f"expected {WORD_SIZE} chars, got {len(line)}"
                    )
                instructions.append(line)
                i += 1

            if not found_dta:
                raise CardReaderError(f"Missing $DTA in job '{job_id}'")

            # Collect data cards
            data_cards = []
            found_end  = False
            while i < len(cards):
                line = cards[i]
                if line.startswith('$END'):
                    found_end = True
                    i += 1
                    break
                if line.startswith('$DTA'):
                    raise CardReaderError(f"Multiple $DTA in job '{job_id}'")
                if line.startswith('$AMJ'):
                    raise CardReaderError(f"Missing $END in job '{job_id}' — new $AMJ found")
                data_cards.append(line)
                i += 1

            if not found_end:
                raise CardReaderError(f"Missing $END in job '{job_id}'")

            jobs.append(Job(job_id, time_limit, line_limit, instructions, data_cards))

        return jobs


# ---------------------------------------------------------------------------
# Loader
# ---------------------------------------------------------------------------

class Loader:
    def load(self, machine, job):
        machine.reset()
        for addr, card in enumerate(job.instructions):
            if addr >= MEMORY_SIZE:
                raise OverflowError("Program exceeds memory size")
            machine.write(addr, card[:WORD_SIZE])
        machine.PC = 0


# ---------------------------------------------------------------------------
# Terminate signal
# ---------------------------------------------------------------------------

class TerminateJob(Exception):
    def __init__(self, code=ErrorCode.NONE):
        self.code = code
        super().__init__(ErrorCode.message(code))


# ---------------------------------------------------------------------------
# Executor
# ---------------------------------------------------------------------------

class Executor:
    """
    Fetch-decode-execute cycle.
    Instructions: GD, PD, H only.
    """

    def __init__(self, machine, job):
        self.machine = machine
        self.job     = job
        self._dispatch = {
            'GD': self.exec_GD,
            'PD': self.exec_PD,
            'H':  self.exec_H,
            'H ': self.exec_H,
        }

    # --- trace helper ---

    def _trace(self, ic, ir, detail):
        if TRACE_MODE:
            print(f"  TRACE | IC={ic:02d} | IR={ir.rstrip()!r:<6} | {detail}")

    # --- main loop ---

    def run(self):
        try:
            while True:
                if not (0 <= self.machine.PC < MEMORY_SIZE):
                    raise TerminateJob(ErrorCode.OUT_OF_BOUNDS)
                self._fetch()
                self._decode_and_execute()
                self.machine.TTC += 1
                if self.machine.TTC > self.job.time_limit:
                    raise TerminateJob(ErrorCode.TIME_LIMIT_EXCEEDED)

        except TerminateJob as t:
            self.job.error_code = t.code
            if t.code != ErrorCode.NONE:
                print(
                    f"  [ERROR] Code={t.code} | {ErrorCode.message(t.code)} "
                    f"| IC={self.machine.MAR} | TTC={self.machine.TTC}"
                )
        except Exception as e:
            self.job.error_code = ErrorCode.ABNORMAL_TERMINATION
            print(
                f"  [ERROR] Code={ErrorCode.ABNORMAL_TERMINATION} | "
                f"Abnormal Termination: {e} | IC={self.machine.MAR}"
            )

    # --- fetch ---

    def _fetch(self):
        m     = self.machine
        m.MAR = m.PC
        m.IR  = m.memory[m.MAR]
        m.PC  = m.PC + 1

    # --- decode and execute ---

    def _decode_and_execute(self):
        ir      = self.machine.IR
        ic      = self.machine.MAR
        opcode  = ir[0:2].upper().rstrip()
        operand = ir[2:4]

        handler = self._dispatch.get(opcode)
        if handler is None:
            self._trace(ic, ir, f"INVALID opcode '{opcode}'")
            raise TerminateJob(ErrorCode.INVALID_OPCODE)

        try:
            addr = int(operand)
        except ValueError:
            if opcode == 'H':
                addr = None
            else:
                self._trace(ic, ir, f"INVALID operand '{operand}' for {opcode}")
                raise TerminateJob(ErrorCode.INVALID_OPERAND)

        handler(addr, ic)

    # --- instructions ---

    def exec_GD(self, addr, ic):
        if addr < 0 or (addr + CARD_WORDS) > MEMORY_SIZE:
            self._trace(ic, self.machine.IR,
                        f"GD addr={addr} OUT OF BOUNDS")
            raise TerminateJob(ErrorCode.OUT_OF_BOUNDS)

        if not self.job.data_cards:
            self._trace(ic, self.machine.IR,
                        f"GD addr={addr} NO DATA")
            raise TerminateJob(ErrorCode.NO_DATA)

        card = self.job.data_cards.pop(0)
        card = card[:CARD_SIZE].ljust(CARD_SIZE)

        self._trace(ic, self.machine.IR,
                    f"GD  memory[{addr}..{addr+CARD_WORDS-1}] "
                    f"<= '{card.rstrip()}'")

        for i in range(CARD_WORDS):
            self.machine.write(addr + i, card[i*WORD_SIZE:(i+1)*WORD_SIZE])

    def exec_PD(self, addr, ic):
        if addr < 0 or (addr + CARD_WORDS) > MEMORY_SIZE:
            self._trace(ic, self.machine.IR,
                        f"PD addr={addr} OUT OF BOUNDS")
            raise TerminateJob(ErrorCode.OUT_OF_BOUNDS)

        line = ''
        for i in range(CARD_WORDS):
            line += self.machine.read(addr + i)

        self._trace(ic, self.machine.IR,
                    f"PD  memory[{addr}..{addr+CARD_WORDS-1}] "
                    f"=> '{line.rstrip()}'")

        print(line)
        self.machine.LLC += 1

        if self.machine.LLC > self.job.line_limit:
            raise TerminateJob(ErrorCode.LINE_LIMIT_EXCEEDED)

    def exec_H(self, addr, ic):
        self._trace(ic, self.machine.IR,
                    f"H   job '{self.job.job_id}' halting normally")
        raise TerminateJob(ErrorCode.NONE)


# ---------------------------------------------------------------------------
# MOS kernel
# ---------------------------------------------------------------------------

class MOS:
    def __init__(self):
        self.machine = Machine()
        self.reader  = CardReader()
        self.loader  = Loader()

    def run(self, input_stream):
        # Accept both file objects (have .readlines()) and plain iterables
        if hasattr(input_stream, 'readlines'):
            lines = input_stream.readlines()
        else:
            lines = list(input_stream)
        try:
            jobs = self.reader.parse(lines)
        except CardReaderError as e:
            print(f"Job Deck Error: {e}")
            return

        if not jobs:
            print("No jobs found in input.")
            return

        for idx, job in enumerate(jobs):
            if idx > 0:
                print()   # blank line between jobs
            self._run_job(job)

    def _run_job(self, job):
        print(f"----- START JOB (ID: {job.job_id}) -----")

        try:
            pass
