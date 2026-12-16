import os
import random
import queue
import textwrap
import threading
import time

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


def test_threaded_performance():
    '''
    Tests multi-thread performance.
    
    2026-12-15 Example timings:
    
    With python3.15t on linux:
    
        thread-safe build:
    
            test_threaded_performance(): num_threads=1: t=15.166756391525269
            test_threaded_performance(): num_threads=2: t=9.908852338790894
            test_threaded_performance(): num_threads=4: t=11.208652973175049
            test_threaded_performance(): num_threads=8: t=11.034123659133911
            test_threaded_performance(): num_threads=16: t=11.552119970321655
    
        Non-free-thread pymupdf_lite from pypi:
    
            test_threaded_performance(): num_threads=1: t=14.89270281791687
            test_threaded_performance(): num_threads=2: t=17.470489025115967
            test_threaded_performance(): num_threads=4: t=17.24064588546753
            test_threaded_performance(): num_threads=8: t=17.009096384048462
            test_threaded_performance(): num_threads=16: t=16.82284665107727
    
        However there were various warnings and errors with thread-safe build:
        
            warning: openjpeg warning: Found a misplaced 'cmap' box outside jp2h box
            warning: JPX numcomps (1) doesn't match color_space (4)
            syntax error: Failed to read JPX header
            warning: encountered syntax errors; page may not be correct
    '''
    print()
    if os.environ.get('PYODIDE_ROOT'):
        print('test_threads_stress(): not running on Pyodide - cannot create threads.')
        return
    paths = [
            os.path.normpath(f'{__file__}/../../tests/resources/test_3594.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3789.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3705.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3806.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_2871.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_4147.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3725.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_4026.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_2904.pdf'),
            ]
    
    def threadfn():
        while 1:
            path = queue_to_threads.get()
            log(f'Processing: {path}')
            t = time.time()
            if path is None:
                break
            document = pymupdf.open(path)
            for page in document:
                for _ in range(10):
                    text = page.get_text('text')
            t = time.time() - t
            log(f'Finished processing {t=}: {path}')
        
    queue_to_threads = queue.Queue()
    
    def start_thread():
        thread = threading.Thread(target=threadfn, args=(queue_to_threads, queue_from_threads), daemon=1)
        threads.append(thread)
        thread.start()
    
    threads = list()
    
    for i in range(10):
        thread = threading.Thread(target=threadfn, daemon=1)
        threads.append(thread)
        thread.start()
    
    t = time.time()
    
    for path in paths:
        queue_to_threads.put(path)
    
    for _ in threads:
        queue_to_threads.put(None)
    for thread in threads:
        thread.join()
    
    t = time.time() - t
    
    print(f'test_threaded_performance(): {t}')
    
    # Ignore any warnings, which can occur for some pages in the documents.
    wt = pymupdf.TOOLS.mupdf_warnings()
    

def test_threaded_warnings():
    '''
    '''
    print()
    if pymupdf.mupdf_version_tuple < (1, 29):
        print('Not running because mupdf too old: {pymupdf.mupdf_version=}.')
        return
    
    print(f'{pymupdf.mupdf.internal_get_multithreaded()=}')
    
    if os.environ.get('PYODIDE_ROOT'):
        print('test_threads_stress(): not running on Pyodide - cannot create threads.')
        return
    paths = [
            os.path.normpath(f'{__file__}/../../tests/resources/test_3594.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3789.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3705.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3806.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_2871.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_4147.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_3725.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_4026.pdf'),
            os.path.normpath(f'{__file__}/../../tests/resources/test_2904.pdf'),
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
                for _ in range(10):
                    text = page.get_text('text')
            t = time.time() - t
            text = pymupdf.TOOLS.mupdf_warnings()
            text_pre = f'{prefix}mupdf_warnings ({len(text)}):'
            if text:
                log(f'{text_pre}\n' + textwrap.indent(text, f'    '))
            else:
                log(text_pre)
            if verbose:
                log(f'{prefix}Finished processing {t=}: {path}')
        
    queue_to_threads = queue.Queue()
    
    old_mupdf_display_errors = pymupdf.TOOLS.mupdf_display_errors()
    old_mupdf_display_warnings = pymupdf.TOOLS.mupdf_display_warnings()
    
    pymupdf.TOOLS.mupdf_display_errors(0)
    pymupdf.TOOLS.mupdf_display_warnings(0)
    
    results = dict()
    # We deliberately duplicate the first run to avoid startup costs.
    for num_threads in (
            #0,
            #1,
            2,
            ):
        log(f'\n======== {num_threads=}\n')
        results[num_threads] = dict()
        for path_i, path in enumerate(paths):
            log(f'\n---- {num_threads=} {path_i=} {path=}\n')
            
            threads = list()

            for i in range(num_threads):
                thread = threading.Thread(target=threadfn, args=(f'{i+1}/{num_threads}: ', queue_to_threads,), daemon=1)
                threads.append(thread)
                thread.start()

            t = time.time()

            for path in 4 * [path]:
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
            results[num_threads][path_i] = t
    
    log('\n========\n')
    log(f'test_threaded_performance():')
    for num_threads in sorted(results.keys()):
        t = results[num_threads]
        log(f'test_threaded_performance(): {num_threads=}: {t=}')
    
    # Ignore any warnings, which can occur for some pages in the documents.
    wt = pymupdf.TOOLS.mupdf_warnings()
    
    pymupdf.TOOLS.mupdf_display_errors(old_mupdf_display_errors)
    pymupdf.TOOLS.mupdf_display_warnings(old_mupdf_display_warnings)
    
