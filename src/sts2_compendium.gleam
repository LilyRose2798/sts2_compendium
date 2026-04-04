import lustre
import lustre/attribute
import lustre/effect.{type Effect}
import lustre/element.{type Element}
import lustre/element/html

type Model {
  Model
}

const image_url = "https://static.spire.moe/image/sts2/"

pub fn main() {
  let app = lustre.application(init, update, view)
  let assert Ok(_) = lustre.start(app, "#app", Nil)
  Nil
}

type Msg

fn init(_) -> #(Model, Effect(Msg)) {
  let model = Model
  #(model, effect.none())
}

fn update(model: Model, msg: Msg) -> #(Model, Effect(Msg)) {
  case msg {
    _ -> #(model, effect.none())
  }
}

fn view(model: Model) -> Element(Msg) {
  let Model = model
  html.img([attribute.src(image_url <> "ui/card_frame_attack_s.png")])
}
