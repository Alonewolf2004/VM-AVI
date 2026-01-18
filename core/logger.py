import logging
import os
from datetime import datetime
from typing import Optional

class Logger:
    _loggers = {}

    @classmethod
    def get_logger(cls, name: str, log_level: str = "INFO") -> logging.Logger:
        if name in cls._loggers:
            return cls._loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, log_level.upper()))
        
        if not logger.handlers:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.DEBUG)
            
            results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'results')
            os.makedirs(results_dir, exist_ok=True)
            
            log_file = os.path.join(results_dir, f"test_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            file_handler.setFormatter(formatter)
            
            logger.addHandler(console_handler)
            logger.addHandler(file_handler)
        
        cls._loggers[name] = logger
        return logger


def log_stage(stage_name: str):
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger = Logger.get_logger("StageRunner")
            logger.info(f"{'='*20} {stage_name.upper()} STARTED {'='*20}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"{'='*20} {stage_name.upper()} COMPLETED {'='*20}")
                return result
            except Exception as e:
                logger.error(f"{'='*20} {stage_name.upper()} FAILED: {e} {'='*20}")
                raise
        return wrapper
    return decorator
