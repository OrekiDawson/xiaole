use std::{
    collections::HashMap,
    num::{NonZeroU16, NonZeroU32},
    sync::Mutex,
    time::{Duration, Instant},
};

use reqwest::Url;
use serde::Deserialize;

#[derive(Clone, Copy, Default, Deserialize)]
#[serde(default, deny_unknown_fields)]
pub struct Settings {
    connect_timeout_seconds: Option<NonZeroU32>,
    request_timeout_seconds: Option<NonZeroU32>,
    io_timeout_seconds: Option<NonZeroU32>,
    task_timeout_seconds: Option<NonZeroU32>,
    breaker_failures: Option<NonZeroU16>,
    breaker_cooldown_seconds: Option<NonZeroU32>,
    breaker_probes: Option<NonZeroU16>,
}

#[derive(Clone, Copy)]
pub struct Policy {
    pub connect: Duration,
    pub request: Duration,
    pub io: Duration,
    pub task: Duration,
    failures: u16,
    cooldown: Duration,
    probes: u16,
}

impl Settings {
    pub fn policy(self, ark: bool) -> Policy {
        let request_default = if ark { 120 } else { 175 };
        let seconds = |value: Option<NonZeroU32>, default| {
            Duration::from_secs(u64::from(value.map_or(default, NonZeroU32::get)))
        };
        Policy {
            connect: seconds(self.connect_timeout_seconds, 20),
            request: seconds(self.request_timeout_seconds, request_default),
            io: seconds(self.io_timeout_seconds, request_default),
            task: seconds(self.task_timeout_seconds, 4 * request_default + 15),
            failures: self.breaker_failures.map_or(5, NonZeroU16::get),
            cooldown: seconds(self.breaker_cooldown_seconds, 30),
            probes: self.breaker_probes.map_or(1, NonZeroU16::get),
        }
    }
}

#[derive(Clone, Copy)]
enum State {
    Closed { failures: u16 },
    Open { until: Instant },
    Probing { active: u16 },
}

struct Circuit {
    state: State,
    generation: u64,
}

#[derive(Default)]
pub struct Circuits(Mutex<HashMap<Url, Circuit>>);

pub enum Health {
    Success,
    Transient,
    Rejected,
}

pub struct Permit<'a> {
    circuits: &'a Circuits,
    endpoint: &'a Url,
    generation: u64,
    policy: Policy,
}

impl Circuits {
    pub fn enter<'a>(&'a self, endpoint: &'a Url, policy: Policy) -> Option<Permit<'a>> {
        let mut states = self.0.lock().unwrap_or_else(|error| error.into_inner());
        let circuit = states.entry(endpoint.clone()).or_insert(Circuit {
            state: State::Closed { failures: 0 },
            generation: 0,
        });
        match &mut circuit.state {
            State::Closed { .. } => (),
            State::Open { until } if Instant::now() >= *until => {
                circuit.generation += 1;
                circuit.state = State::Probing { active: 1 };
            }
            State::Probing { active } if *active < policy.probes => *active += 1,
            _ => return None,
        }
        Some(Permit {
            circuits: self,
            endpoint,
            generation: circuit.generation,
            policy,
        })
    }
}

impl Permit<'_> {
    pub fn finish(self, health: Health) {
        let mut states = self
            .circuits
            .0
            .lock()
            .unwrap_or_else(|error| error.into_inner());
        let Some(circuit) = states.get_mut(self.endpoint) else {
            return;
        };
        if circuit.generation != self.generation {
            return;
        }
        let open = |circuit: &mut Circuit| {
            circuit.generation += 1;
            circuit.state = State::Open {
                until: Instant::now() + self.policy.cooldown,
            };
        };
        match (&mut circuit.state, health) {
            (State::Closed { failures }, Health::Transient) => {
                *failures += 1;
                if *failures >= self.policy.failures {
                    open(circuit);
                }
            }
            (State::Closed { failures }, Health::Success | Health::Rejected) => *failures = 0,
            (State::Probing { active }, Health::Success) => {
                *active -= 1;
                if *active == 0 {
                    circuit.state = State::Closed { failures: 0 };
                }
            }
            (State::Probing { .. }, _) => open(circuit),
            (State::Open { .. }, _) => (),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cooldown_probe_limit_and_recovery() {
        let settings = Settings {
            breaker_failures: NonZeroU16::new(1),
            breaker_probes: NonZeroU16::new(2),
            ..Settings::default()
        };
        let policy = settings.policy(false);
        let circuits = Circuits::default();
        let url = Url::parse("http://127.0.0.1/first").unwrap();
        let expire = || {
            circuits.0.lock().unwrap().get_mut(&url).unwrap().state = State::Open {
                until: Instant::now(),
            };
        };
        let old = circuits.enter(&url, policy).unwrap();
        circuits
            .enter(&url, policy)
            .unwrap()
            .finish(Health::Transient);
        old.finish(Health::Success);
        assert!(circuits.enter(&url, policy).is_none());
        expire();
        let first = circuits.enter(&url, policy).unwrap();
        let second = circuits.enter(&url, policy).unwrap();
        assert!(circuits.enter(&url, policy).is_none());
        first.finish(Health::Transient);
        second.finish(Health::Success);
        assert!(circuits.enter(&url, policy).is_none());
        expire();
        circuits
            .enter(&url, policy)
            .unwrap()
            .finish(Health::Success);
        assert!(circuits.enter(&url, policy).is_some());
    }
}
