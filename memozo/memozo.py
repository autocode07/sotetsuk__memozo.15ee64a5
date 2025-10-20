import os
import functools
import inspect
import codecs
import pickle

from . import utils


class Memozo(object):

    def __init__(self, path='./'):
        self.base_path = path

    def __call__(self, name=None, ext='file'):

        def wrapper(func):
            """TODO: Implement this function"""
            _name = func.__name__ if name is None else name

            @functools.wraps(func)
            def _wrapper(*args, **kwargs):
                # get cached data path
                args_bound = utils.get_bound_args(func, *args, **kwargs)
                args_str = utils.get_args_str(args_bound)
                sha1 = utils.get_hash(_name, func.__name__, args_str)
                file_path = os.path.join(self.base_path, "{}_{}.{}".format(_name, sha1, ext))

                # if cached data exists, return cached data
                if utils.log_exisits(self.base_path, _name, func.__name__, args_str) and os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        return pickle.load(f)

                # if no cached data exists, call function and cache result
                result = func(*args, **kwargs)
        
                # save result to cache
                with open(file_path, 'wb') as f:
                    pickle.dump(result, f)
            
                return result

            return _wrapper

        return wrapper

    def generator(self, name=None, ext='file'):

        def wrapper(func):
            _name = func.__name__ if name is None else name

            @functools.wraps(func)
            def _wrapper(*args, **kwargs):
                # get cached data path
                args = utils.get_bound_args(func, *args, **kwargs)
                args_str = utils.get_args_str(args)
                sha1 = utils.get_hash(_name, func.__name__, args_str)
                file_path = os.path.join(self.base_path, "{}_{}.{}".format(_name, sha1, ext))

                # if cached data exists, return generator using cached data
                if utils.log_exisits(self.base_path, _name, func.__name__, args_str) and os.path.exists(file_path):
                    def gen_cached_data():
                        with codecs.open(file_path, 'r', utils.ENCODING) as f:
                            for line in f:
                                yield line
                    return gen_cached_data

                gen = func(*args, **kwargs)

                # if no cached data exists, generator not only yield value but save value at each iteration
                def generator_with_cache(gen, file_path):
                    with codecs.open(file_path, 'w', utils.ENCODING) as f:
                        for e in gen:
                            f.write(e)
                            yield e

                return generator_with_cache(gen, file_path)

            return _wrapper

        return wrapper
