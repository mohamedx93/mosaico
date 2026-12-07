from mosaicolabs.comm import MosaicoClient
from mosaicolabs.enum import SequenceStatus
from mosaicolabs.models.core import Message
from mosaicolabs.models.data import Vector3d
from mosaicolabs.models.sensors import IMU


def test_sequence_create_without_topics_is_discarded(mosaico_client: MosaicoClient):
    """A writer closed without topics succeeds: the server discards its empty session"""
    sequence_name = "test_sequence_create_without_topics_is_discarded"
    with mosaico_client.sequence_create(sequence_name, {}) as writer:
        pass
    assert writer.status == SequenceStatus.Finalized

    shandler = mosaico_client.sequence_handler(sequence_name)
    assert shandler is not None
    assert shandler.sessions == []

    # With no sessions left, the sequence can be deleted without `recursive=True`
    mosaico_client.sequence_delete(sequence_name)


def test_sequence_update_without_topics_is_discarded(mosaico_client: MosaicoClient):
    """An update closed without topics succeeds and leaves the sequence unchanged"""
    sequence_name = "test_sequence_update_without_topics_is_discarded"
    with mosaico_client.sequence_create(sequence_name, {}) as writer:
        topic_writer = writer.topic_create("/imu", {}, IMU)
        assert topic_writer is not None
        topic_writer.push(
            Message(
                timestamp_ns=0,
                data=IMU(
                    acceleration=Vector3d(x=0, y=0, z=0),
                    angular_velocity=Vector3d(x=0, y=0, z=0),
                ),
            )
        )

    # Exiting the block raises nothing
    with mosaico_client.sequence_update(sequence_name):
        pass

    shandler = mosaico_client.sequence_handler(sequence_name)
    assert shandler is not None
    assert shandler.reload() is True
    assert len(shandler.sessions) == 1
    assert shandler.topics == ["/imu"]

    mosaico_client.sequence_delete(sequence_name, recursive=True)
