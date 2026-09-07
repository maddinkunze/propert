from propert import instanceproperty

from ._common import InvalidTestStateException

def test_basic_usage():
    class Test:
        @instanceproperty
        def instance_property(self):
            return 100

    assert Test().instance_property == 100
    try:
        Test.instance_property # type: ignore
        raise InvalidTestStateException("Accessing instanceproperty from class should raise AttributeError")
    except InvalidTestStateException:
        raise
    except:
        pass
