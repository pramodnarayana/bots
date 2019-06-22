#!/usr/bin/env python
from __future__ import print_function
from __future__ import unicode_literals

import sys

from bots import botsinit, botsglobal, botslib

if sys.version_info[0] > 2:
    basestring = unicode = str
    xrange = range
    unichr = chr

'''
no plugin needed.
run in commandline.
should give no errors.
utf-16 etc are reported.
'''

def assertraise(expect, msg2, *args, **kwargs):
    """ ... """
    try:
        raise botslib.BotsError(msg2, *args, **kwargs)
    except Exception as msg:
        if not isinstance(msg, unicode):
            msg = unicode(msg)
            #~ print('not unicode', type(msg), expect)
            #~ print('Error xxx\n', msg)
        if expect:
            if unicode(expect) != msg.strip():
                print(expect, '(expected)')
                print(msg, '(received)')
        txt = botslib.txtexc()
        if not isinstance(txt, unicode):
            print('Error txt\n', txt)

# .decode(): bytes->unicode
# .encode(): unicode -> bytes


def testrun():
    """ ... """
    print('\n')
    # normal, valid handling
    assertraise('','',{'test1':'test1','test2':'test2','test3':'test3'})
    assertraise('0test','0test',{'test1':'test1','test2':'test2','test3':'test3'})
    assertraise('0test test1 test2','0test %(test1)s %(test2)s %(test4)s',{'test1':'test1','test2':'test2','test3':'test3'})
    assertraise('1test test1 test2 test3','1test %(test1)s %(test2)s %(test3)s',{'test1':'test1','test2':'test2','test3':'test3'})
    assertraise('2test test1 test2 test3','2test %(test1)s %(test2)s %(test3)s',{'test1':'test1','test2':'test2','test3':'test3'})

    # different inputs in BotsError
    assertraise('3test','3test')
    assertraise('4test test1 test2','4test %(test1)s %(test2)s %(test3)s',{'test1':'test1','test2':'test2'})
    assertraise('5test test1 test2','5test %(test1)s %(test2)s %(test3)s',test1='test1',test2='test2')
    assertraise('6test','6test %(test1)s %(test2)s %(test3)s','test1')
    assertraise("7test ['test1', 'test2']",'7test %(test1)s %(test2)s %(test3)s',test1=['test1','test2'])
    assertraise("8test {'test1': 'test1', 'test2': 'test2'}",'8test %(test1)s %(test2)s %(test3)s',test1={'test1':'test1','test2':'test2'})
    # assertraise("9test [<module 'bots.botslib' from '/home/hje/Bots/botsdev/bots/botslib.pyc'>, <module 'bots.botslib' from '/home/hje/Bots/botsdev/bots/botslib.pyc'>]",
    #            '9test %(test1)s %(test2)s %(test3)s',test1=[botslib,botslib])

    # different charsets in BotsError
    assertraise('12test test1 test2 test3','12test %(test1)s %(test2)s %(test3)s',{'test1':'test1','test2':'test2','test3':'test3'})
    assertraise('13test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 test2\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 test3\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202',
                '13test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 %(test1)s %(test2)s %(test3)s',
                {'test1':'test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202','test2':'test2\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202','test3':'test3\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202'})
    assertraise('14test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202',
                '14test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 %(test1)s'.encode('utf_8'),
                {'test1':'test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202'.encode('utf_8')})
    assertraise('15test test1',
                '15test %(test1)s',
                {'test1':'test1'.encode('utf_16')})
    assertraise('16test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202',
                '16test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 %(test1)s',
                {'test1':'test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202'.encode('utf_16')})
    assertraise('17test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202',
                '17test\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202 %(test1)s',
                {'test1':'test1\u00E9\u00EB\u00FA\u00FB\u00FC\u0103\u0178\u01A1\u0202'.encode('utf_32')})
    assertraise('18test\u00E9\u00EB\u00FA\u00FB\u00FC test1\u00E9\u00EB\u00FA\u00FB\u00FC',
                '18test\u00E9\u00EB\u00FA\u00FB\u00FC %(test1)s',
                {'test1':'test1\u00E9\u00EB\u00FA\u00FB\u00FC'.encode('latin_1')})
    assertraise('19test test1',
                '19test %(test1)s',
                {'test1':'test1'.encode('cp500')})
    assertraise('20test test1',
                '20test %(test1)s',
                {'test1':'test1'.encode('euc_jp')})

    # make utf-8 unicode string,many chars
    l = []
    for i in xrange(0, pow(256, 2)):
        l.append(unichr(i))
    s = ''.join(l)
    print(type(s))
    assertraise('', s)
    s2 = s.encode('utf-8', 'surrogatepass')
    print(type(s2))
    assertraise('', s2)
    
    # make iso-8859-1 string,many chars
    l = []
    for i in range(0, 256):
        l.append(chr(i))
    s = ''.join(l)
    print(type(s))
    # print(s)
    assertraise('', s)
    s2 = s.encode('latin_1')
    print(type(s2))
    assertraise('', s2)


if __name__ == '__main__':
    botsinit.generalinit('config')
    botsinit.initbotscharsets()
    botsglobal.logger = botsinit.initenginelogging('engine')
    botsglobal.ini.set('settings','debug','False')
    testrun()
    botsglobal.ini.set('settings','debug','True')
    testrun()
    
