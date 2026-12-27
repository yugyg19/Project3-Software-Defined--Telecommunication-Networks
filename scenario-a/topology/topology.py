
#!/usr/bin/env python3

from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info


def create_topology():

    # Create Mininet network
    net = Mininet(
        controller=None,
        switch=OVSSwitch,
        link=TCLink,
        build=False,
        autoSetMacs=True
    )

    # Add hosts
    info("*** Adding hosts\n")

    h1 = net.addHost('h1', ip='10.0.0.1/24')
    h2 = net.addHost('h2', ip='10.0.0.2/24')
    h3 = net.addHost('h3', ip='10.0.0.3/24')
    h4 = net.addHost('h4', ip='10.0.0.4/24')

    # Add switches
    info("*** Adding switches\n")

    s1 = net.addSwitch(
        's1',
        dpid='0000000000000001',
        protocols='OpenFlow13'
    )

    s2 = net.addSwitch(
        's2',
        dpid='0000000000000002',
        protocols='OpenFlow13'
    )

    s3 = net.addSwitch(
        's3',
        dpid='0000000000000003',
        protocols='OpenFlow13'
    )

    # Configure link parameters
    info("*** Configuring traffic shaping\n")

    link_options = {
        'bw': 100,
        'delay': '1ms',
        'loss': 0,
        'max_queue_size': 1000,
        'use_tbf': True,
        'latency_ms': 50
    }

    # Connect hosts and switches
    info("*** Adding links\n")

    net.addLink(h1, s1, **link_options)
    net.addLink(h2, s1, **link_options)

    net.addLink(s1, s2, **link_options)
    net.addLink(s2, s3, **link_options)

    net.addLink(h3, s3, **link_options)
    net.addLink(h4, s3, **link_options)

    # Build and start network
    info("*** Building network\n")
    net.build()

    info("*** Starting switches\n")
    net.start()

    info("*** Network started\n")

    # Open Mininet CLI
    info("*** Run pingall to test connectivity\n")
    CLI(net)

    # Stop network
    info("*** Stopping network\n")
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    create_topology()

