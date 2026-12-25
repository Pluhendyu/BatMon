import unittest
from app import demo
from batmon_pdf import build_pdf
from diagnostics import segment
from streamlit.testing.v1 import AppTest


class TestReports(unittest.TestCase):
    def test_manual(self):
        pdf=build_pdf('Ручной ввод',None,([12.3,9.1,14.2],True,None))
        self.assertTrue(pdf.startswith(b'%PDF-'))

    def test_graph(self):
        f=demo()
        levels=segment(f.time_s.to_numpy(),f.voltage_v.to_numpy(),5,6)
        for analysis in [None,(levels,True,(5,6))]:
            self.assertTrue(build_pdf('Модель АКБ',f,analysis).rstrip().endswith(b'%%EOF'))

    def test_modes(self):
        a=AppTest.from_file('batmon.py',default_timeout=25).run()
        self.assertFalse(a.exception)
        for mode in ['Файл CSV','PostgreSQL','Ручной ввод']:
            a.radio[0].set_value(mode).run()
            self.assertFalse(a.exception)
        for field,v in zip(a.number_input,[12.3,9.1,14.2]):
            field.set_value(v)
        a.checkbox[0].check().run()
        self.assertFalse(a.exception)
        self.assertIn('3,20',a.subheader[0].value)
        self.assertTrue(a.get('download_button'))


if __name__=='__main__':
    unittest.main(verbosity=2)
