# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import django
from django.core.validators import validate_unicode_slug
from django.utils.translation import gettext as _

from .botsconfig import (
    ERROR, DONE, RESEND, NO_RETRY,
    SPLITUP, TRANSLATED,
)
from . import botsglobal
from . import models
from .models import reverse_lazy
from . import viewlib


HIDDENINPUT = django.forms.widgets.HiddenInput


limit = 15
if botsglobal.ini:
    limit = botsglobal.ini.getint('settings', 'limit', limit)

limits = (
    (10, '10'),
    (15, '15'),
    (20, '20'),
    (25, '25'),
    (30, '30'),
    (50, '50'),
    (75, '75'),
    (100, '100'),
    #~ (0, 'ALL'),
)
if limit not in [a for a, b in limits]:
    limits += ((limit, str(limit)),)
limits = tuple(sorted(limits))

refreshs = (
    (0, '---'),
    (60, _('1 min')),
    (120, _('2 mins')),
    (300, _('5 mins')),
    (600, _('10 mins')),
    (1200, _('20 mins')),
    (1800, _('30 mins')),
    (2700, _('45 mins')),
    (3600, _('1 hour')),
)

statust_choices = [('', _('Status')),] + models.STATUST
report_status = [('', _('Status')), (ERROR, _('Error')), (0, _('Done'))]

filename_widget_title = _('Enter filename(s): (several values possible: myfile.xml -myfile_xxx.xml ...)')
reference_widget_title = _('Enter reference(s): (several values possible: 123456 -12345678 ...)')


class BotsForm(django.forms.Form):
    idta = django.forms.IntegerField(required=False, label=_('Index'))
    sortedby = django.forms.CharField(required=False, initial='ts', widget=HIDDENINPUT())
    sortedasc = django.forms.BooleanField(required=False, initial=False, widget=HIDDENINPUT())
    datefrom = django.forms.DateTimeField(
        required=False, initial=viewlib.datetimefrom, label=_('Date from'))
    dateuntil = django.forms.DateTimeField(
        required=False, initial=viewlib.datetimeuntil, label=_('Date until'))
    page = django.forms.IntegerField(required=False, initial=1)
    limit = django.forms.ChoiceField(required=False, choices=limits, initial=limit)
    refresh = django.forms.ChoiceField(required=False, choices=refreshs, initial=0)
    selection = django.forms.ChoiceField(choices=[], required=False, initial='')
    _popup = django.forms.CharField(
        required=False, initial='', label=_('Menu display'), widget=HIDDENINPUT())

    idta.widget.attrs.update(
        title=idta.label, placeholder=idta.label,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    datefrom.widget.attrs.update(
        size='15', title=datefrom.label, placeholder=datefrom.label,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    dateuntil.widget.attrs.update(
        size='15', title=dateuntil.label, placeholder=dateuntil.label,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super(BotsForm, self).__init__(*args, **kwargs)
        self.fields['selection'].choices = viewlib.get_user_selections(self)


class Select(BotsForm):
    template = 'bots/selectform.html'
    selection_name = django.forms.CharField(required=False)
    selection_name.widget.attrs.update(
        placeholder=_('Selection'), size='10',
        title=_('Name of the selection to be saved'),
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
        # pattern='[A-Za-z0-9 ]+',
    )

    def __init__(self, *args, **kwargs):
        super(Select, self).__init__(*args, **kwargs)
        for field in ['page', 'limit', 'refresh']:
            self.fields[field].widget = HIDDENINPUT()
        self.fields['_popup'].widget = django.forms.RadioSelect(
            choices=(('', _('Yes')), ('1', _('No'))))
        self.fields['selection'].widget.attrs.update(
            onchange="document.location.href='%s?select&selection=' + this.value;" % self.action)

    def clean_selection_name(self):
        """Clean invalid characters"""
        selection_name = self.cleaned_data.get('selection_name')
        if selection_name:
            validate_unicode_slug(selection_name)
        return selection_name


class View(BotsForm):

    def __init__(self, *args, **kwargs):
        super(View, self).__init__(*args, **kwargs)
        self.fields['sortedasc'].widget.choices = [(True, '▲'), (False, '▼')]
        for field in ['page', 'limit', 'refresh', 'idta']:
            self.fields[field].widget.attrs.update(onchange='this.form.submit();')
        self.fields['selection'].widget.attrs.update(
            onchange="document.location.href='%s?selection=' + this.value;" % self.action)


class ReportsForm(BotsForm):
    related_view = 'reports'
    action = reverse_lazy('bots:reports')

    status = django.forms.ChoiceField(
        choices=report_status,
        required=False,
        initial='',
        label=_('State'),
    )
    rsrv1 = django.forms.CharField(
        required=False, label=_('Commandline'), max_length=256,
        widget=django.forms.Textarea(),
    )
    acceptance = django.forms.ChoiceField(
        choices=[('', 'False'), (1, _('True'))],
        required=False,
        initial='',
        label=_('Acceptance'),
    )

    rsrv1.widget.attrs.update(
        placeholder=_('Commandline'),
        rows=1, cols=25,
        title=_('Enter command line: (several value possible: myroute -myroute_test ...)'),
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )


class SelectReports(Select, ReportsForm):
    title = _('Select reports')


class ViewReports(View, ReportsForm):
    template = 'bots/reports.html'

    def __init__(self, *args, **kwargs):
        super(ViewReports, self).__init__(*args, **kwargs)
        self.fields['status'].widget.attrs = {'onchange': 'this.form.submit();'}
        self.fields['acceptance'].widget.attrs = {'onchange': 'this.form.submit();'}


class IncomingForm(BotsForm):
    related_view = 'incoming'
    action = reverse_lazy('bots:incoming')

    statust = django.forms.ChoiceField(
        choices=statust_choices,
        required=False,
        initial='',
        label=_('Status'),
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    fromchannel = django.forms.ChoiceField(choices=[], required=False, label=_('From channel'))
    tochannel = django.forms.ChoiceField(choices=[], required=False, label=_('To channel'))
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    ineditype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    inmessagetype = django.forms.ChoiceField(choices=[], required=False)
    outeditype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    outmessagetype = django.forms.ChoiceField(choices=[], required=False)
    infilename = django.forms.CharField(
        required=False, label=_('InFile'), max_length=256,
        widget=django.forms.Textarea(),
    )
    outfilename = django.forms.CharField(
        required=False, label=_('OutFile'), max_length=256,
        widget=django.forms.Textarea(),
    )
    errortext = django.forms.CharField(
        required=False, label=_('Error'), max_length=70,
        widget=django.forms.Textarea(),
    )
    lastrun = django.forms.BooleanField(required=False, initial=False)
    retransmit = django.forms.BooleanField(required=False, initial=False, label=_('ReReceive'))

    infilename.widget.attrs.update(
        placeholder=_('Incoming filename'),
        rows=1, cols=15,
        title=filename_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
        # autofocus=True,
    )
    outfilename.widget.attrs.update(
        placeholder=_('Outgoing filename'),
        rows=1, cols=15,
        title=filename_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    errortext.widget.attrs.update(
        placeholder=_('Error text'),
        rows=1, cols=15,
        title=_('Search error'),
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )

    def __init__(self, *args, **kwargs):
        super(IncomingForm, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['inmessagetype'].choices = models.getinmessagetypes()
        self.fields['outmessagetype'].choices = models.getoutmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['fromchannel'].choices = models.getfromchannels()
        self.fields['tochannel'].choices = models.gettochannels()


class SelectIncoming(Select, IncomingForm):
    title = _('Select incoming')


class ViewIncoming(View, IncomingForm):
    template = 'bots/incoming.html'

    def __init__(self, *args, **kwargs):
        super(ViewIncoming, self).__init__(*args, **kwargs)
        for field in [
                'statust', 'idroute', 'fromchannel', 'tochannel', 'frompartner', 'topartner',
                'ineditype', 'inmessagetype', 'outeditype', 'outmessagetype',
                'retransmit', 'lastrun']:
            self.fields[field].widget.attrs = {'onchange': 'this.form.submit();'}


class DocumentForm(BotsForm):
    related_view = 'document'
    action = reverse_lazy('bots:document')

    status = django.forms.TypedChoiceField(
        choices=[models.DEFAULT_ENTRY, (SPLITUP, _('Document-in')), (TRANSLATED, _('Document-out'))],
        required=False,
        coerce=int,
        label=_('Phase'),
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    fromchannel = django.forms.ChoiceField(choices=[], required=False, label=_('From channel'))
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    editype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    messagetype = django.forms.ChoiceField(required=False)
    confirmtype = django.forms.ChoiceField(
        choices=models.CONFIRMTYPELIST, required=False, initial=''
    )
    contenttype = django.forms.CharField(required=False, label=_('Content-Type'), max_length=35)
    reference = django.forms.CharField(
        required=False, label=_('Reference'), max_length=70,
        widget=django.forms.Textarea(),
    )
    lastrun = django.forms.BooleanField(required=False, initial=False)

    contenttype.widget.attrs.update(
        placeholder=_('text/xml'), size='6',
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    reference.widget.attrs.update(
        placeholder=_('Enter reference'),
        rows=1, cols=20,
        title=reference_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )

    def __init__(self, *args, **kwargs):
        super(DocumentForm, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['messagetype'].choices = models.getoutmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['fromchannel'].choices = models.getfromchannels()


class SelectDocument(Select, DocumentForm):
    title = _('Select document')


class ViewDocument(View, DocumentForm):
    template = 'bots/document.html'

    def __init__(self, *args, **kwargs):
        super(ViewDocument, self).__init__(*args, **kwargs)
        self.fields['reference'].widget.attrs.update(autofocus=True)
        for field in [
                'status', 'idroute', 'fromchannel', 'frompartner', 'topartner',
                'editype', 'messagetype', 'confirmtype', 'lastrun']:
            self.fields[field].widget.attrs = {'onchange': 'this.form.submit();'}


class OutgoingForm(BotsForm):
    action = reverse_lazy('bots:outgoing')
    related_view = 'outgoing'

    statust = django.forms.ChoiceField(
        choices=[
            ('', _('Status')),
            (ERROR, _('Error')), (DONE, _('Done')),
            (RESEND, _('Resend')), (NO_RETRY, _('No retry')),
        ],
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
    filename = django.forms.CharField(
        required=False, label=_('OutFile'), max_length=256,
        widget=django.forms.Textarea(),
    )
    reference = django.forms.CharField(
        required=False, label=_('Reference'), max_length=70,
        widget=django.forms.Textarea(),
    )
    errortext = django.forms.CharField(
        required=False, label=_('Error'), max_length=70,
        widget=django.forms.Textarea(),
    )
    lastrun = django.forms.BooleanField(required=False, initial=False)
    retransmit = django.forms.BooleanField(required=False, initial=False, label=_('Resend'))

    filename.widget.attrs.update(
        placeholder=_('Enter filename'),
        rows=1, cols=15,
        title=filename_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    reference.widget.attrs.update(
        placeholder=_('Enter reference'),
        rows=1, cols=20,
        title=reference_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    errortext.widget.attrs.update(
        placeholder=_('Error text'),
        rows=1, cols=20,
        title=_('Search error'),
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )

    def __init__(self, *args, **kwargs):
        super(OutgoingForm, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['messagetype'].choices = models.getoutmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['tochannel'].choices = models.gettochannels()


class SelectOutgoing(Select, OutgoingForm):
    title = _('Select outgoing')


class ViewOutgoing(View, OutgoingForm):
    template = 'bots/outgoing.html'

    def __init__(self, *args, **kwargs):
        super(ViewOutgoing, self).__init__(*args, **kwargs)
        for field in [
                'statust', 'idroute', 'tochannel', 'frompartner', 'topartner',
                'editype', 'messagetype', 'retransmit', 'lastrun']:
            self.fields[field].widget.attrs = {'onchange': 'this.form.submit();'}


class ProcessForm(BotsForm):
    related_view = 'process'
    action = reverse_lazy('bots:process')

    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    fromchannel = django.forms.ChoiceField(choices=[], required=False, label=_('From channel'))
    tochannel = django.forms.ChoiceField(choices=[], required=False, label=_('To channel'))
    errortext = django.forms.CharField(
        required=False, label=_('Error'), max_length=70,
        widget=django.forms.Textarea(),
    )
    lastrun = django.forms.BooleanField(required=False, initial=False)

    errortext.widget.attrs.update(
        placeholder=_('Error'),
        rows=1, cols=20,
        title=_('Search process error'),
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )

    def __init__(self, *args, **kwargs):
        super(ProcessForm, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['fromchannel'].choices = models.getfromchannels()
        self.fields['tochannel'].choices = models.gettochannels()


class SelectProcess(Select, ProcessForm):
    title = _('Select process errors')


class ViewProcess(View, ProcessForm):
    template = 'bots/process.html'

    def __init__(self, *args, **kwargs):
        super(ViewProcess, self).__init__(*args, **kwargs)
        for field in ['idroute', 'fromchannel', 'tochannel', 'lastrun']:
            self.fields[field].widget.attrs = {'onchange': 'this.form.submit();'}


class ConfirmForm(BotsForm):
    related_view = 'confirm'
    action = reverse_lazy('bots:confirm')

    confirmtype = django.forms.ChoiceField(
        choices=models.CONFIRMTYPELIST, required=False, initial='',
        label=_('Confirm Type'),
    )
    confirmed = django.forms.ChoiceField(
        choices=[models.DEFAULT_ENTRY, ('0', _('Pending ...')), ('1', _('Confirmed'))],
        required=False,
        initial='0',
        label=_('Confirmation'),
    )
    idroute = django.forms.ChoiceField(choices=[], required=False, initial='', label=_('Route'))
    editype = django.forms.ChoiceField(choices=models.EDITYPESLIST, required=False)
    messagetype = django.forms.ChoiceField(choices=[], required=False)
    frompartner = django.forms.ChoiceField(choices=[], required=False, label=_('From partner'))
    topartner = django.forms.ChoiceField(choices=[], required=False, label=_('To partner'))
    fromchannel = django.forms.ChoiceField(choices=[], required=False, label=_('From channel'))
    tochannel = django.forms.ChoiceField(choices=[], required=False, label=_('To channel'))
    filename = django.forms.CharField(
        required=False, label=_('File'), max_length=256,
        widget=django.forms.Textarea(),
    )
    reference = django.forms.CharField(
        required=False, label=_('Reference'), max_length=70,
        widget=django.forms.Textarea(),
    )

    filename.widget.attrs.update(
        placeholder=_('File'),
        rows=1, cols=10,
        title=filename_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )
    reference.widget.attrs.update(
        placeholder=_('Enter reference'),
        rows=1, cols=12,
        title=reference_widget_title,
        onkeydown="if (event.keyCode == 13) { this.form.submit(); return false; }",
    )

    def __init__(self, *args, **kwargs):
        super(ConfirmForm, self).__init__(*args, **kwargs)
        self.fields['idroute'].choices = models.getroutelist()
        self.fields['messagetype'].choices = models.getallmessagetypes()
        self.fields['frompartner'].choices = models.getpartners()
        self.fields['topartner'].choices = models.getpartners()
        self.fields['fromchannel'].choices = models.getfromchannels()
        self.fields['tochannel'].choices = models.gettochannels()


class SelectConfirm(Select, ConfirmForm):
    title = _('Select confirmations')


class ViewConfirm(View, ConfirmForm):
    template = 'bots/confirm.html'

    def __init__(self, *args, **kwargs):
        super(ViewConfirm, self).__init__(*args, **kwargs)
        self.fields['reference'].widget.attrs.update(autofocus=True)
        for field in [
                'confirmtype', 'idroute', 'fromchannel', 'tochannel', 'confirmed',
                'frompartner', 'topartner', 'editype', 'messagetype']:
            self.fields[field].widget.attrs = {'onchange': 'this.form.submit();'}


class UploadFileForm(django.forms.Form):
    file = django.forms.FileField(
        label=_('Plugin to read'),
        required=True,
        widget=django.forms.widgets.FileInput(attrs={'size': '100'}),
    )


class PlugoutForm(django.forms.Form):
    action = reverse_lazy('bots:plugout')
    template = 'bots/plugout.html'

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
    action = reverse_lazy('bots:delete')
    template = 'bots/delete.html'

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
