"""Full verification and independent numerical replay of the P10 evidence."""
import argparse
import re
from audit import audit
from verify import ROOT, digest, require, signed, load, compare_raw, close, SOURCES

E_REGISTER = 'aafb4e452f981dc5b41a8377a3a67aba3ae941ad328707e3e9baf91e854c13a9'


def wave_names(run):
    require(re.fullmatch('E[123]',run) is not None,'unregistered wave attempt')
    prefix = 'wave-'+run
    files = [*SOURCES,'waves.py','reproduce.py','E-registration.json',
             'E-controls.json',prefix+'-candidate.json','requirements.txt']
    for i in range(1,int(run[1])):
        prior = 'wave-E'+str(i)
        files.extend([prior+'-decision.json',prior+'-candidate.json'])
    return files


def registration_e():
    require(digest((ROOT/'E-registration.json').read_bytes()) == E_REGISTER,'wave registration')
    return signed('E','registration')


def frozen_wave(run):
    paths = wave_names(run)
    registration = registration_e()
    prefix = 'wave-'+run
    freeze = signed(prefix,'freeze')
    require(registration['utc']<freeze['utc'], 'wave freeze order')
    require(set(paths) <= set(freeze['files']), 'incomplete wave freeze')
    require(freeze['files']['E-controls.json'] == registration['prior_control_sha256'],
            'wave roster mismatch')
    roster = load(ROOT/'E-controls.json')
    require(type(roster) is dict and roster,'missing independent controls')
    for i in range(1,int(run[1])):
        prior = 'wave-E'+str(i)
        previous = signed(prior,'decision')
        require(previous['utc']<freeze['utc'],'wave prior decision order')
        old = signed(prior,'freeze')
        name = prior+'-candidate.json'
        require(freeze['files'][name] == old['files'][name], 'previous wave graph changed')
        roster['retired_E'+str(i)] = load(ROOT/name)
    return freeze,load(ROOT/(prefix+'-candidate.json')),roster


def wave_replay(run,full):
    freeze,candidate,roster = frozen_wave(run)
    prefix = 'wave-'+run
    vote = signed(prefix,'decision')
    record_name = prefix+'-results.json'
    raw_name = prefix+'-paired.csv.gz'
    require({prefix+'-freeze.json',record_name,raw_name} <= set(vote['files']),
            'missing wave evidence')
    require(freeze['utc'] <= vote['started'] < vote['utc'],'wave measurement order')
    seed = bytes.fromhex(vote['seed'])
    require(len(seed)==32 and digest(seed)==registration_e()['seed_sha256'][run],
            'wave seed opening')
    record = load(ROOT/record_name)
    require(record['task']==run and vote['verdict'] in ('approve','veto','inconclusive'),
            'wave identity or verdict')
    if vote['verdict']=='approve':
        require(record['numerical_pass'] and vote['shape_confirmed'] and vote['originality_confirmed'],
                'wave approval lacks support')
    if full:
        from waves import evaluate
        current,raw = evaluate(run,seed,candidate,roster,timed=False)
        for key in ('task','inventory','criteria','numerical_pass','intervals'):
            require(current[key]==record[key], 'wave check '+key)
        for arm in record['inventory']:
            close(current['random_maxima'][arm],record['random_maxima'][arm],'wave held '+arm)
            for precision in ('binary64','binary32'):
                for metric in ('relative','speed'):
                    close(current[precision][arm][metric]['error'],
                          record[precision][arm][metric]['error'], precision+' '+arm+' '+metric)
        compare_raw((ROOT/raw_name).read_bytes(),raw)
    print(run, vote['verdict'], 'recomputed' if full else 'signed',
          'numerical_pass='+str(record['numerical_pass']),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs',nargs='*',help='optional selection, e.g. A2 D E1')
    parser.add_argument('--signatures-only',action='store_true')
    args = parser.parse_args()
    requested = args.runs
    if not requested:
        earlier = sorted(p.name[:2] for p in ROOT.glob('??-decision.json'))
        waves = sorted(p.name[5:7] for p in ROOT.glob('wave-E?-decision.json'))
        require(earlier == sorted(p.name[:2] for p in ROOT.glob('??-freeze.json')),
                'missing original decision')
        require(waves == sorted(p.name[5:7] for p in ROOT.glob('wave-E?-freeze.json')),
                'missing wave decision')
        require({'A1','A2','B1','C1'}<=set(earlier),'missing known attempts')
        registration_e()
        requested = [*earlier,'D',*waves]
    for run in requested:
        if run=='D':
            # Skip the numerical packages for the optional short audit.
            if args.signatures_only:
                reg = signed('D','registration')
                stop = signed('D','feasibility')
                require(reg['utc'] < stop['utc'] and stop['opened_draws']==stop['nominations']==0
                        and stop['verdict']=='feasibility_stop','D feasibility status')
                print('D signed feasibility stop, zero nominations',flush=True)
            else:
                from D_feasibility import confirm
                confirm(True)
        elif run.startswith('E'):
            wave_replay(run,not args.signatures_only)
        else:
            audit(run,not args.signatures_only)
    print('Verified',len(requested),'P10 records, including all selected vetoes.')


if __name__=='__main__':
    main()
