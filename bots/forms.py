from __future__ import unicode_literals

import django
from django.utils.translation import ugettext as _

from . import models
from . import viewlib

HIDDENINPUT = django.forms.widgets.HiddenInput


class Select(django.forms.Form):
    datefrom = django.forms.DateTimeField(
        initial=viewlib.datetimefrom, label=_('Date from')
    )
    dateuntil = django.forms.DateTimeField(
        initial=viewlib.datetimeuntil, label=_('Date until')
    )
    page = django.forms.IntegerField(required=False, initial=1, widget=HIDDENINPUT())
    sortedby = django.forms.CharField(initial='ts', widget=HIDDENINPUT())
    sortedasc = django.forms.BooleanField(initial=False, required=False, widget=HIDDENINPUT())


class View(django.forms.Form):
    datefrom = django.forms.DateTimeField(
        required=False, initial=viewlib.datetimefrom, widget=HIDDENINPUT()
    )
    dateuntil = django.forms.DateTimeField(
        required=False, initial=viewlib.datetimeuntil, widget=HIDDENINPUT()
    )
    page = django.forms.IntegerField(required=False, initial=1, widget=HIDDENINPUT())
    sortedby = django.forms.CharField(required=False, initial='ts', widget=HIDDENINPUT())
    sortedasc = django.forms.BooleanField(required=False, initial=False, widget=HIDDENINPUT())


class SelectReports(Select):
    template = 'bots/selectform.html'
    action = '/reports/'
    title = _('Select reports')
    status = django.forms.ChoiceField(
        choices=[models.DEFAULT_ENTRY, ('1', _('Error')), ('0', _('Done'))],
        required=False,
        initial='',
        label=_('Status'),
    )


class ViewReports(View):
    template = 'bots/reports.html'
    action = '/reports/'
    status = django.forms.IntegerField(required=False, initial='', widget=HIDDENINPUT())


class SelectIncoming(Select):
    template = 'bots/selectform.html'
    action = '/incoming/'
    title = _('Select incoming')
    statust = django.forms.ChoiceField(
        choices=[models.DEFAULT_ENTRY, ('1', _('Error')), ('3', _('Done'))],
        required=False,
        initial='',
        label=_('Status'),
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    fromchannel = django.forms.ChoiceField(choices=[], required=False, label=_('From channel'))
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    ineditype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    inmessagetype = django.forms.ChoiceField(choices=[], required=False)
    outeditype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    outmessagetype = django.forms.ChoiceField(choices=[], required=False)
    infilename = django.forms.CharField(required=False, label=_('Filename'), max_length=70)
    lastrun = django.forms.BooleanField(required=False, initial=False)
    errortext = django.forms.CharField(required=False, label=_('Error'), max_length=70)

    def __init__(self, *args, **kwargs):
        super(SelectIncoming, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['inmessagetype'].choices = models.getinmessagetypes()
        self.fields['outmessagetype'].choices = models.getoutmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['fromchannel'].choices = models.getfromchannels()


class ViewIncoming(View):
    template = 'bots/incoming.html'
    action = '/incoming/'
    statust = django.forms.IntegerField(required=False, initial='', widget=HIDDENINPUT())
    idroute = django.forms.CharField(required=False, widget=HIDDENINPUT())
    fromchannel = django.forms.CharField(required=False, widget=HIDDENINPUT())
    frompartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    topartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    ineditype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    inmessagetype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    outeditype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    outmessagetype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    infilename = django.forms.CharField(required=False, widget=HIDDENINPUT(), max_length=256)
    lastrun = django.forms.BooleanField(required=False, initial=False, widget=HIDDENINPUT())
    errortext = django.forms.CharField(required=False, widget=HIDDENINPUT())


class SelectDocument(Select):
    template = 'bots/selectform.html'
    action = '/document/'
    title = _('Select document')
    status = django.forms.TypedChoiceField(
        choices=[(0, '---------')] + models.STATUS,
        required=False,
        initial=0,
        coerce=int,
        label=_('Status'),
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    editype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    messagetype = django.forms.ChoiceField(required=False)
    lastrun = django.forms.BooleanField(required=False, initial=False)
    reference = django.forms.CharField(required=False, label=_('Reference'), max_length=70)

    def __init__(self, *args, **kwargs):
        super(SelectDocument, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['messagetype'].choices = models.getoutmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()


class ViewDocument(View):
    template = 'bots/document.html'
    action = '/document/'
    status = django.forms.IntegerField(required=False, initial=0, widget=HIDDENINPUT())
    idroute = django.forms.CharField(required=False, widget=HIDDENINPUT())
    frompartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    topartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    editype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    messagetype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    lastrun = django.forms.BooleanField(required=False, initial=False, widget=HIDDENINPUT())
    reference = django.forms.CharField(required=False, widget=HIDDENINPUT())


class SelectOutgoing(Select):
    template = 'bots/selectform.html'
    action = '/outgoing/'
    title = _('Select outgoing')
    statust = django.forms.ChoiceField(
        choices=[models.DEFAULT_ENTRY, ('1', _('Error')), ('3', _('Done')), ('4', _('Resend'))],
        required=False,
        initial='',
        label=_('Status'),
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    tochannel = django.forms.ChoiceField(choices=[], required=False, label=_('To channel'))
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    editype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    messagetype = django.forms.ChoiceField(required=False)
    filename = django.forms.CharField(required=False, label=_('Filename'), max_length=256)
    lastrun = django.forms.BooleanField(required=False, initial=False)
    errortext = django.forms.CharField(required=False, label=_('Error'), max_length=70)

    def __init__(self, *args, **kwargs):
        super(SelectOutgoing, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['messagetype'].choices = models.getoutmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['tochannel'].choices = models.gettochannels()


class ViewOutgoing(View):
    template = 'bots/outgoing.html'
    action = '/outgoing/'
    statust = django.forms.IntegerField(required=False, initial='', widget=HIDDENINPUT())
    idroute = django.forms.CharField(required=False, widget=HIDDENINPUT())
    tochannel = django.forms.CharField(required=False, widget=HIDDENINPUT())
    frompartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    topartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    editype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    messagetype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    filename = django.forms.CharField(required=False, widget=HIDDENINPUT())
    lastrun = django.forms.BooleanField(required=False, initial=False, widget=HIDDENINPUT())
    errortext = django.forms.CharField(required=False, widget=HIDDENINPUT())


class SelectProcess(Select):
    template = 'bots/selectform.html'
    action = '/process/'
    title = _('Select process errors')
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    lastrun = django.forms.BooleanField(required=False, initial=False)

    def __init__(self, *args, **kwargs):
        super(SelectProcess, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()


class ViewProcess(View):
    template = 'bots/process.html'
    action = '/process/'
    idroute = django.forms.CharField(required=False, widget=HIDDENINPUT())
    lastrun = django.forms.BooleanField(required=False, initial=False, widget=HIDDENINPUT())


class SelectConfirm(Select):
    template = 'bots/selectform.html'
    action = '/confirm/'
    title = _('Select confirmations')
    confirmtype = django.forms.ChoiceField(
        choices=models.CONFIRMTYPELIST, required=False, initial='0'
    )
    confirmed = django.forms.ChoiceField(
        choices=[('0', 'All runs'), ('1', 'Current run'), ('2', 'Last run')],
        required=False,
        initial='0',
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    editype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    messagetype = django.forms.ChoiceField(choices=[], required=False)
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    fromchannel = django.forms.ChoiceField(choices=[], required=False, label=_('From channel'))
    tochannel = django.forms.ChoiceField(choices=[], required=False, label=_('To channel'))

    def __init__(self, *args, **kwargs):
        super(SelectConfirm, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['messagetype'].choices = models.getallmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['fromchannel'].choices = models.getfromchannels()
        self.fields['tochannel'].choices = models.gettochannels()


class ViewConfirm(View):
    template = 'bots/confirm.html'
    action = '/confirm/'
    confirmtype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    confirmed = django.forms.CharField(required=False, widget=HIDDENINPUT())
    idroute = django.forms.CharField(required=False, widget=HIDDENINPUT())
    editype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    messagetype = django.forms.CharField(required=False, widget=HIDDENINPUT())
    frompartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    topartner = django.forms.CharField(required=False, widget=HIDDENINPUT())
    fromchannel = django.forms.CharField(required=False, widget=HIDDENINPUT())
    tochannel = django.forms.CharField(required=False, widget=HIDDENINPUT())


class UploadFileForm(django.forms.Form):
    file = django.forms.FileField(
        label=_('Plugin to read'),
        required=True,
        widget=django.forms.widgets.FileInput(attrs={'size': '100'}),
    )


class PlugoutForm(django.forms.Form):
    databaseconfiguration = django.forms.BooleanField(
        required=False,
        initial=True,
        label=_('Database configuration'),
        help_text=_('Routes, channels, translations, partners, etc. from the database.'),
    )
    umlists = django.forms.BooleanField(
        required=False,
        initial=True,
        label=_('User code lists'),
        help_text=_('Your user code data from the database.'),
    )
    fileconfiguration = django.forms.BooleanField(
        required=False,
        initial=True,
        label=_('Script files'),
        help_text=_('[bots/usersys] Grammars, mapping scrips, routes scripts, etc.'),
    )
    infiles = django.forms.BooleanField(
        required=False,
        initial=True,
        label=_('Input files'),
        help_text=_('[bots/botssys/infile] Example/test edi files.'),
    )
    charset = django.forms.BooleanField(
        required=False,
        initial=False,
        label=_('Edifact character sets'),
        help_text=_('[bots/usersys/charsets] Seldom needed, only if changed.'),
    )
    databasetransactions = django.forms.BooleanField(
        required=False,
        initial=False,
        label=_('Database transactions'),
        help_text=_(
            'Transaction details of all bots runs from the database.'
            ' Only for support purposes, on request.'
            ' May generate a very large plugin!'
        ),
    )
    data = django.forms.BooleanField(
        required=False,
        initial=False,
        label=_('All transaction files'),
        help_text=_(
            '[bots/botssys/data] Copies of all incoming, intermediate and outgoing files.'
            ' Only for support purposes, on request.'
            ' May generate a very large plugin!'
        ),
    )
    logfiles = django.forms.BooleanField(
        required=False,
        initial=False,
        label=_('Log files'),
        help_text=_(
            '[bots/botssys/logging] Log files from engine, webserver etc.'
            ' Only for support purposes, on request.'
        ),
    )
    config = django.forms.BooleanField(
        required=False,
        initial=False,
        label=_('Configuration files'),
        help_text=_(
            '[bots/config] Your customised configuration files.'
            ' Only for support purposes, on request.'
        ),
    )
    database = django.forms.BooleanField(
        required=False,
        initial=False,
        label=_('SQLite database'),
        help_text=_(
            '[bots/botssys/sqlitedb] Entire database file.'
            ' Only for support purposes, on request.'
        ),
    )


class DeleteForm(django.forms.Form):
    delacceptance = django.forms.BooleanField(
        required=False,
        label=_('Delete transactions in acceptance testing'),
        initial=True,
        help_text=_(
            'Delete runs, reports, incoming, outgoing, data files from acceptance testing.'
        ),
    )
    deltransactions = django.forms.BooleanField(
        required=False,
        label=_('Delete transactions'),
        initial=True,
        help_text=_('Delete runs, reports, incoming, outgoing, data files.'),
    )
    deloutfile = django.forms.BooleanField(
        required=False,
        label=_('Delete botssys/outfiles'),
        initial=False,
        help_text=_('Delete files in botssys/outfile.'),
    )
    delcodelists = django.forms.BooleanField(
        required=False,
        label=_('Delete user code lists'),
        initial=False,
        help_text=_('Delete user code lists.'),
    )
    deluserscripts = django.forms.BooleanField(
        required=False,
        label=_('Delete all user scripts'),
        initial=False,
        help_text=_('Delete all scripts in usersys (grammars, mappings etc) except charsets.'),
    )
    delinfile = django.forms.BooleanField(
        required=False,
        label=_('Delete botssys/infiles'),
        initial=False,
        help_text=_('Delete files in botssys/infile.'),
    )
    delconfiguration = django.forms.BooleanField(
        required=False,
        label=_('Delete configuration'),
        initial=False,
        help_text=_('Delete routes, channels, translations, partners etc.'),
    )
    delpersist = django.forms.BooleanField(
        required=False,
        label=_('Delete persist'),
        initial=False,
        help_text=_('Delete the persist information.'),
    )
