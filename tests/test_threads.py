import json
import multiprocessing
import os
import random
import queue
import textwrap
import threading
import time

import util

import pymupdf


def log(text):
    print(f'{__file__}:  {threading.get_native_id()=} {text}', flush=1)


def threadfn(queue_to_threads, queue_from_threads):
    def tlog(text):
        log(f'### threadfn(): {text}')
    try:
        documents = list()
        while 1:
            action = queue_to_threads.get()
            #tlog(f'{action=}')
            if action == 'quit':
                break
            elif isinstance(action, tuple) and len(action) == 2 and action[0] == 'open':
                path = action[1]
                #tlog(f'Opening {path=}.')
                document = pymupdf.open(path)
                #tlog(f'Have opened {path=}.')
                documents.append(document)
            elif action == 'gettext':
                if documents:
                    document_i = random.randrange(len(documents))
                    document = documents[document_i]
                    page = document[random.randrange(len(document))]
                    text = page.get_text()
            elif action == 'close':
                if len(documents) >= 2:
                    document_i = random.randrange(len(documents))
                    del documents[document_i]
            else:
                assert 0, f'Unrecognised {action=}.'

        #tlog(f'Sending to queue_from_threads: {threading.current_thread()=}.')
        queue_from_threads.put(threading.current_thread())
    except Exception as e:
        tlog(f'error: {e}')
        queue_from_threads.put(e)
            

def test_threads_stress():

    print()
    if os.environ.get('PYODIDE_ROOT'):
        print('test_threads_stress(): not running on Pyodide - cannot create threads.')
        return
    paths = [
            os.path.normpath(f'{__file__}/../../tests/resources/test_3594.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3789.pdf'),
            ]
    
    threads = list()
    
    queue_to_threads = queue.Queue()
    queue_from_threads = queue.Queue()
    
    def put(action):
        #log(f'test_threads_stress(): Sending {action=}.')
        queue_to_threads.put(action)
    
    class Stats:
        pass
    stats = Stats()
    stats.num_opens = 0
    stats.num_gettexts = 0
    stats.num_threads_max = 0
    
    def start_thread():
        thread = threading.Thread(target=threadfn, args=(queue_to_threads, queue_from_threads), daemon=1)
        threads.append(thread)
        thread.start()
        stats.num_threads_max = max(stats.num_threads_max, len(threads))
    
    def quit_thread():
        put('quit')
        stopped_thread = queue_from_threads.get()
        assert isinstance(stopped_thread, threading.Thread), f'A thread has failed: {stopped_thread}'
        #log(f'{stopped_thread=}')
        stopped_thread.join()
        if 0:
            log(f'threads ({len(threads)}):')
            for thread in threads:
                log(f'    {thread=}')
            log(f'{stopped_thread=}')
        threads.remove(stopped_thread)
    
    def open_document():
        path = paths[random.randrange(len(paths))]
        put(('open', path))
        stats.num_opens += 1
    
    for i in range(10):
        start_thread()
        open_document()
    
    numits = 1000
    for i in range(numits):
        op = random.randrange(100)
        if 0:
            log('')
            log(f'{i+1}/{numits}')
            log(f'{len(threads)=}.')
            log(f'{stats.num_opens=}.')
            log(f'{stats.num_gettexts=}.')
            log(f'{op=}.')
        if op < 10:
            # Create new thread.
            start_thread()
        elif op < 15:
            if len(threads) >= 2:
                quit_thread()
        elif op < 30:
            # Open document in a thread.
            open_document()
        elif op == 40:
            # Close document in a thread.
            if threads:
                put('close')
        elif op < 100:
            # get text.
            put('gettext')
            stats.num_gettexts +=1 
        else:
            assert 0, f'Unrecognised {op=}'
    
    log(f'End:')
    log(f'{len(threads)=} {stats.num_opens=} {stats.num_gettexts=} {stats.num_threads_max=}.')
    
    for _ in range(len(threads)):
        quit_thread()
    
    # Ignore any warnings, which can occur for some pages in the documents.
    wt = pymupdf.TOOLS.mupdf_warnings()
    

def test_threads_performance(record_property):
    '''
    Example timings:
    
        [Note that we process each document multiprocessing.cpu_count() times
        in order to be able to detect improvements which theoretically could
        use all cores. Hence one cannot directly compare different machines.]
    
        2026-12-22.
        
        Inputs:
            tests/resources/test_3594.pdf
            tests/resources/test_3789.pdf
            tests/resources/test_3705.pdf
            tests/resources/test_3806.pdf
            tests/resources/test_2871.pdf
            tests/resources/test_4147.pdf
            tests/resources/test_3725.pdf
            tests/resources/test_4026.pdf
            tests/resources/test_2904.pdf

        * Each value is time in seconds that it takes to process a document multiprocessing.cpu_count() times.
        * Each row is for a specific number of worker threads.
        * Each column is for one document from the above list.
        
        Linux venv-aptest-3.15.0rc2-64t Lenovo x230:
            multiprocessing.cpu_count()=4
            
            num_threads= 0:   2.12   3.79   0.87   1.08   0.33   0.07   0.13   0.31   0.41
            num_threads= 1:   2.11   3.81   0.97   1.14   0.27   0.06   0.13   0.29   0.36
            num_threads= 2:   1.75   3.08   1.08   0.78   0.20   0.05   0.16   0.18   0.27
            num_threads= 4:   2.04   2.47   0.94   0.52   0.21   0.04   0.18   0.18   0.25
            num_threads= 8:   2.11   2.97   1.10   0.59   0.20   0.05   0.19   0.22   0.29
    
        Windows python3.15.3-64t G14 ROG Zephyrus:
            multiprocessing.cpu_count()=16

            num_threads= 0:   7.33  12.90   3.44   3.84   0.87   0.20   0.35   0.99   0.97
            num_threads= 1:   6.34  12.42   3.31   3.50   0.78   0.22   0.33   0.99   0.98
            num_threads= 2:   4.99   7.73   2.48   2.08   0.57   0.12   0.39   0.64   0.72
            num_threads= 4:   4.42   5.89   2.32   1.17   0.46   0.11   0.41   0.46   0.60
            num_threads= 8:   5.15   6.14   2.79   0.84   0.48   0.09   0.49   0.43   0.58
            num_threads=16:   7.30   7.30   4.87   0.83   0.60   0.12   0.69   0.52   0.65
            num_threads=32:   7.41   7.28   4.79   0.82   0.60   0.10   0.67   0.52   0.66

    '''
    print()
    if util.skip_slow_tests(test_threads_performance):
        return
        
    if pymupdf.mupdf_version_tuple < (1, 29):
        print('Not running because mupdf too old: {pymupdf.mupdf_version=}.')
        return
    
    if not pymupdf._build.thread_safe:
        print(f'test_threaded_warnings(): Not running because {pymupdf._build.thread_safe=}.')
        return
    
    print(f'{pymupdf.mupdf.internal_get_multithreaded()=}')
    
    if os.environ.get('PYODIDE_ROOT'):
        print('test_threads_stress(): not running on Pyodide - cannot create threads.')
        return
    paths = [
            'tests/resources/test_3594.pdf',
            'tests/resources/test_3789.pdf',
            'tests/resources/test_3705.pdf',
            'tests/resources/test_3806.pdf',
            'tests/resources/test_2871.pdf',
            'tests/resources/test_4147.pdf',
            'tests/resources/test_3725.pdf',
            'tests/resources/test_4026.pdf',
            'tests/resources/test_2904.pdf',
            ]
    
    verbose = 0
    
    log(f'{pymupdf.mupdf.internal_context_get().master=} {hex(pymupdf.mupdf.internal_context_get_value())=}')
    def threadfn(prefix, queue_to_threads):
        
        pymupdf.mupdf.fz_set_warning_callback(pymupdf.JM_mupdf_warning)
        pymupdf.mupdf.fz_set_error_callback(pymupdf.JM_mupdf_error)
        
        while 1:
            path = queue_to_threads.get()
            if verbose:
                log(f'{prefix}{pymupdf.mupdf.internal_context_get().master=} {hex(pymupdf.mupdf.internal_context_get_value())=}')
                log(f'{prefix}Processing: {path}')
            if path is None:
                break
            t = time.time()
            document = pymupdf.open(path)
            for page in document:
                for _ in range(1):  # Increase to lengthen the test.
                    text = page.get_text('text')
            t = time.time() - t
            if verbose:
                text = pymupdf.TOOLS.mupdf_warnings()
                text_pre = f'{prefix}mupdf_warnings ({len(text)}):'
                if text:
                    log(f'{text_pre}\n' + textwrap.indent(text, f'    '))
                else:
                    log(text_pre)
                log(f'{prefix}Finished processing {t=}: {path}')
        
    queue_to_threads = queue.Queue()
    
    old_mupdf_display_errors = pymupdf.TOOLS.mupdf_display_errors()
    old_mupdf_display_warnings = pymupdf.TOOLS.mupdf_display_warnings()
    
    pymupdf.TOOLS.mupdf_display_errors(0)
    pymupdf.TOOLS.mupdf_display_warnings(0)
    
    results = dict()
    # We test num_threads=2^N for N=0, 1, 2, 4, ... up to and including the
    # first time that 2**N > multiprocessing.cpu_count().
    num_threads = 0 # Zero means use main thread.
    while 1:
        log(f'\n======== {num_threads=}\n')
        for path in paths:
            log(f'\n---- {num_threads=} {path=}\n')
            
            threads = list()
            for i in range(num_threads):
                thread = threading.Thread(
                        target=threadfn,
                        args=(
                            f'{i+1}/{num_threads}: ',
                            queue_to_threads,
                            ),
                        daemon=1,
                        )
                threads.append(thread)
                thread.start()

            t = time.time()

            for path in multiprocessing.cpu_count() * [path]:
                queue_to_threads.put(path)

            if num_threads:
                for _ in threads:
                    queue_to_threads.put(None)
                for thread in threads:
                    thread.join()
            else:
                queue_to_threads.put(None)
                threadfn('0/0', queue_to_threads)

            t = time.time() - t
            results.setdefault('num_threads', dict()).setdefault(num_threads, dict()).setdefault('path', dict())[path] = t
            
        if num_threads > multiprocessing.cpu_count():
            break
        num_threads = 2*num_threads if num_threads else 1
    
    log('\n========\n')
    log(f'test_threaded_performance():')
    log(f'{multiprocessing.cpu_count()=}')
    for num_threads in sorted(results['num_threads'].keys()):
        text = f'num_threads={num_threads:>2}:'
        for path in sorted(results['num_threads'][num_threads]['path'].keys()):
            t = results['num_threads'][num_threads]['path'][path]
            text +=  ' ' + f'{t:.2f}'.rjust(6)
        log(text)
    
    
    # Need to serialise into a json string, otherwise we end up with
    # xml-to-json creating a json-style string that uses single quotes, which
    # json cannot decode.
    #
    record_property('results.json', json.dumps(results))
    
    # Ignore any warnings, which can occur for some pages in the documents.
    wt = pymupdf.TOOLS.mupdf_warnings()
    
    pymupdf.TOOLS.mupdf_display_errors(old_mupdf_display_errors)
    pymupdf.TOOLS.mupdf_display_warnings(old_mupdf_display_warnings)
