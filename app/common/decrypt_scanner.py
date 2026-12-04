"\u5df2\u89e3\u5bc6\u6587\u4ef6\u5224\u5b9a \u2014\u2014 \u57fa\u4e8e\u8f93\u5165/\u8f93\u51fa\u76ee\u5f55\u6309\u300c\u53bb\u540e\u7f00\u300d\u89c4\u5219\u6bd4\u5bf9\u3002\n\n\u601d\u8def\uff1a\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\uff0c\u5efa\u7acb\u300c\u5df2\u89e3\u5bc6\u76ee\u6807\u57fa\u540d\u96c6\u5408\u300d\uff1b\u904d\u5386\u8f93\u5165\u6587\u4ef6\uff0c\u975e\u52a0\u5bc6\u6587\u4ef6\u8df3\u8fc7\uff0c\n\u52a0\u5bc6\u6587\u4ef6\u6309\u53bb\u540e\u7f00\u89c4\u5219\u7b97\u51fa\u76ee\u6807\u57fa\u540d\u5e76\u67e5\u96c6\u5408\u2014\u2014\u547d\u4e2d\u5373\u5df2\u89e3\u5bc6\uff0c\u672a\u547d\u4e2d\u5373\u5f85\u89e3\u5bc6\u3002\n\u56e0 um \u8f93\u51fa\u6587\u4ef6\u540d\u4e0e\u8f93\u5165\u4e0d\u4e00\u5b9a\u4e00\u81f4\uff0c\u6b64\u5904\u4ee5\u300c\u53bb\u540e\u7f00\u57fa\u540d\u300d\u5728\u8f93\u51fa\u76ee\u5f55\u4e2d\u5339\u914d\u3002\n"

import os
from pathlib import Path

from .utils import is_encrypted_file, is_music_file, target_basename


def list_encrypted_files(input_dir) -> list:
    "\u626b\u63cf\u8f93\u5165\u76ee\u5f55\u9876\u5c42\uff0c\u8fd4\u56de\u52a0\u5bc6\u6587\u4ef6\u8def\u5f84\u5217\u8868\uff08\u4e0d\u9012\u5f52\u3001\u4e0d\u542b\u4efb\u4f55 UI \u4f9d\u8d56\uff09\u3002\n\n    common \u5c42\u5355\u70b9\u63d0\u4f9b\u76ee\u5f55\u626b\u63cf\uff0c\u4f9b view\uff08\u4efb\u52a1\u9875\u5237\u65b0 / \u542f\u52a8\u515c\u5e95\uff09\u590d\u7528\uff0c\n    \u907f\u514d\u5404\u5c42\u5404\u81ea os.listdir \u4ea7\u751f\u89c4\u5219\u6f02\u79fb\u3002\n"
    paths = []
    if not input_dir or not os.path.isdir(input_dir):
        return paths
    try:
        with os.scandir(input_dir) as it:
            for entry in it:
                try:
                    if entry.is_file() and is_encrypted_file(entry.path):
                        paths.append(entry.path)
                except OSError:
                    continue
    except OSError:
        return []
    return paths


def build_decrypted_basenames(output_dir) -> set:
    "\u626b\u63cf\u8f93\u51fa\u76ee\u5f55\uff0c\u8fd4\u56de\u5df2\u89e3\u5bc6\u6587\u4ef6\u7684\u76ee\u6807\u57fa\u540d\u96c6\u5408\uff08\u53bb\u540e\u7f00\uff09\u3002\n\n    \u53ea\u7eb3\u5165\u5e38\u89c1\u97f3\u4e50\u6587\u4ef6\uff1aum \u7684\u89e3\u5bc6\u7ed3\u679c\u4e00\u5b9a\u662f\u97f3\u9891\uff0c\u8f93\u51fa\u76ee\u5f55\u91cc\u7684\n    ``song.txt`` / \u5c01\u9762\u56fe\u7b49\u540c\u540d\u57fa\u540d\u6587\u4ef6\u4e0d\u5e94\u8ba9 ``song.kgm`` \u88ab\u8bef\u5224\u4e3a\u5df2\u89e3\u5bc6\u3002\n"
    names: set = set()
    if not output_dir or not os.path.isdir(output_dir):
        return names
    try:
        for name in os.listdir(output_dir):
            full = os.path.join(output_dir, name)
            if os.path.isfile(full) and is_music_file(name):
                names.add(target_basename(name))
    except OSError:
        pass
    return names


def is_already_decrypted(file_path, decrypted_basenames) -> bool:
    "\u52a0\u5bc6\u6587\u4ef6\u6309\u53bb\u540e\u7f00\u89c4\u5219\u7b97\u76ee\u6807\u57fa\u540d\uff0c\u67e5\u5df2\u89e3\u5bc6\u96c6\u5408\uff0c\u547d\u4e2d\u5373\u5df2\u89e3\u5bc6\u3002"
    return target_basename(Path(file_path).name) in decrypted_basenames


def build_input_basenames(input_dir) -> set:
    "\u626b\u63cf\u8f93\u5165\u76ee\u5f55\uff0c\u8fd4\u56de\u52a0\u5bc6\u6587\u4ef6\u7684\u76ee\u6807\u57fa\u540d\u96c6\u5408\uff08\u7528\u4e8e\u5224\u65ad\u8f93\u51fa\u6587\u4ef6\u6765\u6e90\uff09\u3002"
    names: set = set()
    if not input_dir or not os.path.isdir(input_dir):
        return names
    try:
        for name in os.listdir(input_dir):
            full = os.path.join(input_dir, name)
            if os.path.isfile(full) and is_encrypted_file(full):
                names.add(target_basename(name))
    except OSError:
        pass
    return names


def output_source_label(file_path, input_basenames) -> str:
    "\u5224\u65ad\u8f93\u51fa\u76ee\u5f55\u97f3\u4e50\u6587\u4ef6\u7684\u6765\u6e90\u6807\u7b7e\uff1a\u57fa\u540d\u547d\u4e2d\u52a0\u5bc6\u8f93\u5165 \u2192 \u5df2\u89e3\u5bc6\uff0c\u5426\u5219 \u2192 \u5df2\u6dfb\u52a0\u3002\n\n    \u300c\u5df2\u89e3\u5bc6\u300d= \u7531\u672c\u5de5\u5177\u4ece\u67d0\u4e2a\u52a0\u5bc6\u8f93\u5165\u89e3\u5bc6\u4ea7\u751f\uff1b\u300c\u5df2\u6dfb\u52a0\u300d= \u8f93\u51fa\u76ee\u5f55\u91cc\u539f\u672c\u5c31\u6709\u3001\n    \u4e0d\u5bf9\u5e94\u4efb\u4f55\u52a0\u5bc6\u8f93\u5165\u7684\u97f3\u4e50\u6587\u4ef6\u3002\n"
    return "decrypted" if target_basename(Path(file_path).name) in input_basenames else "added"


def classify_files(paths, output_dir):
    "\u628a\u8f93\u5165\u6587\u4ef6\u5206\u4e3a\uff08\u5df2\u89e3\u5bc6, \u5f85\u89e3\u5bc6, \u8df3\u8fc7\u7684\u975e\u52a0\u5bc6\uff09\u4e09\u7ec4\u3002\n\n    \u8fd4\u56de ``(decrypted, pending, skipped)``\uff0c\u5747\u4e3a\u8def\u5f84\u5217\u8868\u5e76\u4fdd\u6301\u539f\u987a\u5e8f\uff1a\n    - decrypted\uff1a\u52a0\u5bc6\u4e14\u8f93\u51fa\u76ee\u5f55\u5df2\u6709\u5bf9\u5e94\u89e3\u5bc6\u6587\u4ef6\uff1b\n    - pending\uff1a\u52a0\u5bc6\u4f46\u8f93\u51fa\u76ee\u5f55\u5c1a\u65e0\u5bf9\u5e94\u89e3\u5bc6\u6587\u4ef6\uff1b\n    - skipped\uff1a\u975e\u52a0\u5bc6\u6587\u4ef6\uff08\u660e\u6587\u97f3\u9891\u6216\u4e0d\u53d7\u652f\u6301\u683c\u5f0f\uff09\u3002\n"
    decrypted_basenames = build_decrypted_basenames(output_dir)
    decrypted, pending, skipped = [], [], []
    for path in paths:
        if not is_encrypted_file(path):
            skipped.append(path)
        elif is_already_decrypted(path, decrypted_basenames):
            decrypted.append(path)
        else:
            pending.append(path)
    return decrypted, pending, skipped
