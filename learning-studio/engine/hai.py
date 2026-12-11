"""HUMANOVA 0.1: local human capability lab, standard library only."""
import argparse
import json
import sqlite3
import time
from pathlib import Path

QUESTIONS = (
    ('GPIO', 'GPIO pin is configured as input or output to drive an LED?', ('output',), 'Think about the direction of the signal.', 'An output drives the signal; an input reads it.'),
    ('Ohm law', 'A 5 V supply across a 1000 ohm resistor gives how many mA?', ('5', '5 ma', '5ma'), 'Use I = V/R, then convert amperes to milliamperes.', '5 / 1000 A = 5 mA.'),
    ('Binary', 'What is decimal 10 in binary? (digits only)', ('1010',), 'Use the place values 8, 4, 2, 1.', '10 = 8 + 2, so 1010.'),
    ('Logic', 'An AND gate has inputs 1 and 0. What is its output?', ('0',), 'Both inputs must be high for a high output.', 'AND(1,0) = 0.'),
    ('Timing', 'A signal has a period of 0.01 seconds. What is its frequency in Hz?', ('100', '100 hz', '100hz'), 'Frequency is the reciprocal of period.', '1 / 0.01 = 100 Hz.'),
)
TRANSFER = (
    ('GPIO', 'To read a push button with a GPIO pin, configure input or output?', ('input',), 'Consider the direction of the signal.', 'An input reads the button state.'),
    ('Ohm law', 'A 3 V supply across a 1000 ohm resistor gives how many mA?', ('3','3 ma','3ma'), 'Use I = V/R.', '3 / 1000 A = 3 mA.'),
    ('Binary', 'What is decimal 12 in binary? (digits only)', ('1100',), 'Use 8, 4, 2, 1.', '12 = 8 + 4, so 1100.'),
    ('Logic', 'An OR gate has inputs 0 and 1. What is its output?', ('1',), 'OR is high when at least one input is high.', 'OR(0,1) = 1.'),
    ('Timing', 'A signal has a period of 0.02 seconds. What is its frequency in Hz?', ('50','50 hz','50hz'), 'Frequency is the reciprocal of period.', '1 / 0.02 = 50 Hz.'),
)


def connect(path):
    db = sqlite3.connect(path)
    db.executescript('''CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, topic TEXT NOT NULL, body TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, mode TEXT NOT NULL, form TEXT NOT NULL, score INTEGER NOT NULL, total INTEGER NOT NULL, hints INTEGER NOT NULL, seconds REAL NOT NULL, detail TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);''')
    return db


def add_note(db, topic, body):
    if not topic.strip() or not body.strip():
        raise ValueError('Topic and note cannot be empty.')
    with db:
        return db.execute('INSERT INTO notes(topic,body) VALUES (?,?)', (topic.strip(), body.strip())).lastrowid


def search_notes(db, term):
    return db.execute('SELECT id,topic,body FROM notes WHERE instr(lower(topic),lower(?))>0 OR instr(lower(body),lower(?))>0 ORDER BY id DESC LIMIT 50',(term,term)).fetchall()


def delete_note(db, note_id):
    with db:
        return db.execute('DELETE FROM notes WHERE id=?',(note_id,)).rowcount


def correct(answer, accepted):
    return answer.strip().casefold() in accepted


def save_attempt(db, mode, form, score, total, hints, seconds, detail):
    with db:
        db.execute('INSERT INTO attempts(mode,form,score,total,hints,seconds,detail) VALUES (?,?,?,?,?,?,?)',(mode,form,score,total,hints,seconds,json.dumps(detail)))


def run_quiz(db, mode, form, read=input, out=print):
    questions = QUESTIONS if form == 'A' else TRANSFER
    practice = mode == 'guided'
    score = hints = 0
    detail = []
    start = time.monotonic()
    for topic, prompt, accepted, hint, explanation in questions:
        out('\n' + prompt)
        answer = read('Answer' + (' (or ? for a hint)' if practice else '') + ': ')
        used = practice and answer.strip() == '?'
        if used:
            hints += 1
            out('Hint: ' + hint)
            answer = read('Answer: ')
        ok = correct(answer, accepted)
        score += int(ok)
        detail.append({'topic':topic,'correct':ok,'hint':used})
        if practice:
            out(('Correct. ' if ok else 'Not quite. ') + explanation)
    elapsed = time.monotonic() - start
    save_attempt(db, mode, form, score, len(questions), hints, elapsed, detail)
    out(f'\nScore: {score}/{len(questions)} | Hints: {hints} | Time: {elapsed:.1f}s')
    if not practice:
        out('No answers revealed in benchmark mode.')
    return score, hints


def report(db):
    rows = db.execute('SELECT id,created,mode,form,score,total,hints,seconds FROM attempts ORDER BY id').fetchall()
    if not rows:
        print('No attempts recorded yet.')
    for i, date, mode, form, score, total, hints, seconds in rows:
        print(f'{i:3} | {date} UTC | {mode:10} | Form {form} | {score}/{total} | hints {hints} | {seconds:.1f}s')
    print('Modes are self-declared; results are exploratory, not proof of superiority.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path(__file__).with_name('hai.db'))
    args = parser.parse_args()
    db = connect(args.db)
    try:
        print('HUMANOVA v0.1 | Human Capability Lab\nLocal memory and guided electronics practice. No network calls.')
        while True:
            print('\n1. Save knowledge note\n2. Search notes\n3. Delete note\n4. Guided practice (Form A)\n5. Benchmark (unassisted / AI / augmented)\n6. Results\n0. Exit')
            choice = input('Choose: ').strip()
            if choice == '0':
                break
            if choice == '1':
                try:
                    print('Saved note', add_note(db, input('Topic: '), input('Note: ')))
                except ValueError as e:
                    print(e)
            elif choice == '2':
                rows = search_notes(db, input('Search (blank = recent notes): '))
                for i, topic, body in rows:
                    print(f'[{i}] {topic}: {body}')
                if not rows:
                    print('No matching notes.')
            elif choice == '3':
                try:
                    i = int(input('Note ID: '))
                    if input('Delete this note? Type YES: ') == 'YES':
                        print('Deleted.' if delete_note(db,i) else 'Not found.')
                except ValueError:
                    print('Enter a numeric ID.')
            elif choice == '4':
                run_quiz(db,'guided','A')
            elif choice == '5':
                mode = input('Mode (human / ai / augmented): ').strip().lower()
                form = input('Question form (A / B): ').strip().upper()
                if mode not in ('human','ai','augmented') or form not in ('A','B'):
                    print('Invalid mode or form.')
                    continue
                print('AI mode: enter answers from your external AI. Human: no aids. Augmented: use your permitted notes/tools. Timing includes manual entry.')
                run_quiz(db,mode,form)
            elif choice == '6':
                report(db)
            else:
                print('Choose a menu number.')
    except (EOFError, KeyboardInterrupt):
        print('\nExiting.')
    finally:
        db.close()


if __name__ == '__main__':
    main()
