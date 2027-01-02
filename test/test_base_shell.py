
from unittest.mock import patch

from pytest import raises

from base_shell import PROMPT, BaseShell, ShellError, parse_path, parse_args


def test_baseshell():
    shell = BaseShell()

    with raises(ShellError):
        shell.default('')


def test_completedefault():
    shell = BaseShell()
    args = ('', '', 0, 0)
    assert shell.completedefault(*args) == []

    directories = ['hello']
    with patch.object(shell, 'list_dirs', return_value=directories, autospec=True):

        assert shell.completedefault(*args) == ['hello']
        assert shell.completedefault('he', 'bye/he', 4, 6) == ['hello']
        assert shell.completedefault('bye', 'bye', 0, 3) == []
        assert shell.completedefault('hel', 'bye/bye/hel', 8, 11) == ['hello']

        assert shell.completedefault('h', 'one/two h', 8, 9) == ['hello']
        assert shell.completedefault('3', 'one/two t', 8, 9) == []


def test_completedefault_conditional():
    shell = BaseShell()

    mapping = {'dev': ['vm1', 'vm2']}

    # dummy implementation to test conditional behaviour
    def list_dirs(path: list[str]) -> list[str]:

        if not path:
            return list(mapping.keys())

        return mapping.get(path[0], [])

    shell.list_dirs = list_dirs

    args = ('', '', 0, 0)
    assert shell.completedefault(*args) == ['dev']
    assert shell.completedefault('de', 'de', 0, 2) == ['dev']
    assert shell.completedefault('', 'dev/', 4, 5) == mapping['dev']
    assert shell.completedefault('vm', 'dev/vm', 4, 6) == mapping['dev']

    assert shell.completedefault('pr', 'pr', 0, 3) == []
    assert shell.completedefault('', 'prod/', 5, 6) == []


def test_do_cd():
    shell = BaseShell()
    assert shell.prompt == PROMPT
    assert shell.path == []

    shell.do_cd('')
    assert shell.prompt == PROMPT
    assert shell.path == []

    with raises(ShellError):
        shell.do_cd('a b')


def test_do_cd_up():
    shell = BaseShell()
    shell.path = ['a']
    shell.do_cd('..')
    assert shell.path == []

    with raises(ShellError):
        shell.do_cd('..')


def test_do_list_after_cd():
    shell = BaseShell()
    shell.path = ['dev']

    shell.do_list('')
    shell.do_list('users')


def test_parse_path():
    assert parse_path('some') == ['some']
    assert parse_path('DEV   ') == ['dev']
    assert parse_path('   my.name') == ['my.name']
    assert parse_path('dev/users/my.name') == ['dev', 'users', 'my.name']
    assert parse_path('   \t') == []

    with raises(ShellError):
        parse_path('  \\t')

    with raises(ShellError):
        parse_path('!*')

    with raises(ShellError):
        parse_path('one two')


def test_parse_args():
    assert parse_args('') == []
    assert parse_args('a b 2') == [['a'], ['b'], ['2']]
    assert parse_args('a/b/c') == [['a', 'b', 'c']]
    assert parse_args('a/b/c def') == [['a', 'b', 'c'], ['def']]


def test_mutate_path():
    shell = BaseShell()

    path = ['dev', '..']
    shell.mutate_path(path)
    assert path == []

    path = ['..', 'dev']
    with raises(ShellError):
        shell.mutate_path(path)

    path = ['dev', 'vm1']
    shell.mutate_path(path)
    assert path == ['dev', 'vm1']
