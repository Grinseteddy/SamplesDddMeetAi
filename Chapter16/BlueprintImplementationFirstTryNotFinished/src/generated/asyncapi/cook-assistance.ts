/* Generated from contracts/asyncapi/cook-assistance.asyncapi.yaml by json-schema-to-typescript — do not edit. */

/**
 * What the cook needs help with — the discriminator of help requests and answers.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpTopic".
 */
export type HelpTopic = "MENU" | "PREPARATION_STEP" | "INGREDIENTS" | "CATASTROPHE";
/**
 * Who may answer, or who answered.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpProviderType".
 */
export type HelpProviderType = "COMMUNITY" | "GRANDMA_AVATAR" | "CHEF";
/**
 * Lifecycle of a help request.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpRequestStatus".
 */
export type HelpRequestStatus = "REQUESTED" | "CLOSED" | "CANCELLED";
/**
 * Lifecycle of a help.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpStatus".
 */
export type HelpStatus = "PROVIDED" | "ACCEPTED" | "REJECTED";
/**
 * Unit of measure of a substitute ingredient.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "Unit".
 */
export type Unit =
  | "PIECE"
  | "CUP"
  | "TABLE_SPOON"
  | "TEA_SPOON"
  | "FLUID_OUNCES"
  | "PINT"
  | "QUART"
  | "POUND"
  | "KILOGRAM"
  | "GRAM"
  | "LITER"
  | "MILLILITER"
  | "PINCH";
/**
 * The meal a menu proposal is meant for.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "Meal".
 */
export type Meal = "BREAKFAST" | "LUNCH" | "DINNER" | "SUPPER";
/**
 * The content of a help — exactly one of four kinds, told apart by `topic`.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "Answer".
 */
export type Answer = MenuProposal | PreparationStepExplanation | IngredientSubstitutes | CatastropheMitigation;
/**
 * The avatar's answer in its published language, one of four kinds told apart by `answerType`.
 * The anticorruption layer maps `answerType` to a topic. Unknown properties are ignored.
 *
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "GrandmaAvatarAnswer".
 */
export type GrandmaAvatarAnswer =
  | GrandmaAvatarPreparationStepExplanation
  | GrandmaAvatarMenuProposal
  | GrandmaAvatarIngredientSubstitute
  | GrandmaAvatarCatastropheMitigation;

export interface CookAssistanceMessageSchemas {
  MessageHeader?: MessageHeader;
  HelpTopic?: HelpTopic;
  HelpProviderType?: HelpProviderType;
  HelpRequestStatus?: HelpRequestStatus;
  HelpStatus?: HelpStatus;
  Unit?: Unit;
  Meal?: Meal;
  HelpRequestedPayload?: HelpRequestedPayload;
  HelpRequestCancelledPayload?: HelpRequestCancelledPayload;
  HelpRequestClosedPayload?: HelpRequestClosedPayload;
  ChefReviewRequestedPayload?: ChefReviewRequestedPayload;
  HelpProvidedPayload?: HelpProvidedPayload;
  HelpDecidedPayload?: HelpDecidedPayload;
  GrandmaAvatarHelpProvidedPayload?: GrandmaAvatarHelpProvidedPayload;
  GrandmaAvatarAnswer?: GrandmaAvatarAnswer;
  GrandmaAvatarPreparationStepExplanation?: GrandmaAvatarPreparationStepExplanation;
  GrandmaAvatarMenuProposal?: GrandmaAvatarMenuProposal;
  GrandmaAvatarIngredientSubstitute?: GrandmaAvatarIngredientSubstitute;
  GrandmaAvatarCatastropheMitigation?: GrandmaAvatarCatastropheMitigation;
  Answer?: Answer;
  IngredientSubstitutes?: IngredientSubstitutes;
  SubstituteIngredient?: SubstituteIngredient;
  PreparationStepExplanation?: PreparationStepExplanation;
  CatastropheMitigation?: CatastropheMitigation;
  MenuProposal?: MenuProposal;
  Course?: Course;
}
/**
 * Tracing and routing metadata shared by every message of this API.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "MessageHeader".
 */
export interface MessageHeader {
  /**
   * Identifier to trace one cook's help journey end to end, from the request to its end.
   */
  correlationId: string;
  /**
   * Unique identifier for this message; consumers use it to drop duplicates.
   */
  messageId: string;
  /**
   * Source system generating the event — cook-assistance for published events.
   */
  source: string;
}
/**
 * The help request as raised.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpRequestedPayload".
 */
export interface HelpRequestedPayload {
  /**
   * Identity of the help request.
   */
  helpRequestId: string;
  /**
   * The cook who asks (Cook Profile context).
   */
  requester: string;
  /**
   * Short headline of what the cook needs help with.
   */
  title: string;
  /**
   * What the cook needs help with.
   */
  topic: HelpTopic;
  /**
   * The cook's question in their own words.
   */
  description: string;
  /**
   * The recipe (Recipe Catalog context); present except for Menu.
   */
  recipeId?: string | null;
  /**
   * The one step; Preparation step, optional for Catastrophe.
   */
  howToStepId?: string | null;
  /**
   * The one ingredient; Ingredients only.
   */
  ingredientId?: string | null;
  /**
   * Who may answer.
   *
   * @minItems 1
   * @maxItems 2
   */
  addressees: [HelpProviderType, ...HelpProviderType[]];
  /**
   * The selected Chef, for a Menu request addressed to a Chef.
   */
  chefId?: string | null;
  /**
   * The date of the planned meal, for a Menu request addressed to a Chef.
   */
  plannedMealDate?: string | null;
  /**
   * Links to pictures in the Media context (Catastrophe only).
   *
   * @maxItems 10
   */
  pictures: string[];
  /**
   * Lifecycle status after this event.
   */
  status: HelpRequestStatus;
  /**
   * When the system cancels the request if nobody's help was accepted.
   */
  answerDeadline: string;
  /**
   * When the cook raised the request.
   */
  requestedAt: string;
  /**
   * Link to the help request in the Help API.
   */
  helpRequestLink: string;
}
/**
 * A cancelled help request.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpRequestCancelledPayload".
 */
export interface HelpRequestCancelledPayload {
  /**
   * Identity of the help request.
   */
  helpRequestId: string;
  /**
   * The cook who asked.
   */
  requester: string;
  /**
   * Whether the requester cancelled it (B1-S06) or its answer deadline passed (B1-S07).
   */
  cancelledBy: "REQUESTER" | "SYSTEM";
  /**
   * Lifecycle status after this event.
   */
  status: HelpRequestStatus;
  /**
   * When the request was cancelled.
   */
  cancelledAt: string;
  /**
   * Link to the help request in the Help API.
   */
  helpRequestLink: string;
}
/**
 * A help request closed by an accepted help.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpRequestClosedPayload".
 */
export interface HelpRequestClosedPayload {
  /**
   * Identity of the help request.
   */
  helpRequestId: string;
  /**
   * The cook who asked.
   */
  requester: string;
  /**
   * The help whose acceptance closed the request.
   */
  acceptedHelpId: string;
  /**
   * Lifecycle status after this event.
   */
  status: HelpRequestStatus;
  /**
   * When the request was closed.
   */
  closedAt: string;
  /**
   * Link to the help request in the Help API.
   */
  helpRequestLink: string;
  /**
   * Link to the accepted help in the Help API.
   */
  acceptedHelpLink: string;
}
/**
 * A Chef review asked for on a Menu request.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "ChefReviewRequestedPayload".
 */
export interface ChefReviewRequestedPayload {
  /**
   * The Menu request.
   */
  helpRequestId: string;
  /**
   * The cook who asked.
   */
  requester: string;
  /**
   * The Grandma Avatar menu to review.
   */
  helpId: string;
  /**
   * The Chef asked to review it.
   */
  chefId: string;
  /**
   * When the review was asked for.
   */
  requestedAt: string;
  /**
   * Link to the help request in the Help API.
   */
  helpRequestLink: string;
}
/**
 * A help as provided, including its answer.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpProvidedPayload".
 */
export interface HelpProvidedPayload {
  /**
   * Identity of the help.
   */
  helpId: string;
  /**
   * The help request it answers.
   */
  helpRequestId: string;
  /**
   * The cook who asked.
   */
  helpRequester: string;
  /**
   * Short headline of the answer.
   */
  answerTitle: string;
  /**
   * Whether the help comes from the community, the Grandma Avatar or a Chef.
   */
  helpProviderType: HelpProviderType;
  /**
   * The community cook or Chef; absent for the Grandma Avatar.
   */
  helpProvider?: string | null;
  /**
   * The content of the help, of the request's topic.
   */
  answer: Answer;
  /**
   * Lifecycle status after this event.
   */
  status: HelpStatus;
  /**
   * When the help was provided.
   */
  providedAt: string;
  /**
   * Link to the help in the Help API.
   */
  helpLink: string;
  /**
   * Link to the help request in the Help API.
   */
  helpRequestLink: string;
}
/**
 * A sequence of courses for a meal.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "MenuProposal".
 */
export interface MenuProposal {
  /**
   * Marks this answer as a menu proposal.
   */
  topic: "MENU";
  /**
   * Remarks on the menu as a whole.
   */
  note: string;
  /**
   * Number of people.
   */
  servings: number;
  /**
   * The meal the menu is meant for.
   */
  meal: Meal;
  /**
   * Optional advice on how to serve the menu.
   */
  howToServe?: string | null;
  /**
   * The courses, one to ten.
   *
   * @minItems 1
   * @maxItems 10
   */
  courses: [Course, ...Course[]];
}
/**
 * One course of a menu proposal.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "Course".
 */
export interface Course {
  /**
   * The serving step; courses served in parallel share it.
   */
  dish: number;
  /**
   * The recipe to cook for this course.
   */
  recipeId: string;
}
/**
 * How to perform the one recipe step.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "PreparationStepExplanation".
 */
export interface PreparationStepExplanation {
  /**
   * Marks this answer as a preparation step explanation.
   */
  topic: "PREPARATION_STEP";
  /**
   * Same recipe as in the request.
   */
  recipeId: string;
  /**
   * Same step as in the request.
   */
  howToStepId: string;
  /**
   * The explanation.
   */
  description: string;
  /**
   * Links to images that illustrate the step.
   *
   * @maxItems 20
   */
  images?: string[];
}
/**
 * What to use instead of the one ingredient.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "IngredientSubstitutes".
 */
export interface IngredientSubstitutes {
  /**
   * Marks this answer as an ingredient substitute.
   */
  topic: "INGREDIENTS";
  /**
   * Same recipe as in the request.
   */
  recipeId: string;
  /**
   * Same ingredient as in the request.
   */
  ingredientId: string;
  /**
   * One to three ingredients that together replace it.
   *
   * @minItems 1
   * @maxItems 3
   */
  substitutes: [SubstituteIngredient, ...SubstituteIngredient[]];
}
/**
 * An ingredient to use instead, with its quantity.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "SubstituteIngredient".
 */
export interface SubstituteIngredient {
  /**
   * Name of the replacement ingredient.
   */
  name: string;
  /**
   * Quantity; greater than zero.
   */
  value: number;
  /**
   * Unit the quantity is measured in.
   */
  unit: Unit;
}
/**
 * Free text on how to rescue the dish.
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "CatastropheMitigation".
 */
export interface CatastropheMitigation {
  /**
   * Marks this answer as a catastrophe mitigation.
   */
  topic: "CATASTROPHE";
  /**
   * Same recipe as in the request.
   */
  recipeId: string;
  /**
   * Same step as in the request, when the request named one.
   */
  howToStepId?: string | null;
  /**
   * What the cook should do, in free text.
   */
  explanation: string;
}
/**
 * The requester's decision on a help (accepted or rejected).
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "HelpDecidedPayload".
 */
export interface HelpDecidedPayload {
  /**
   * Identity of the help.
   */
  helpId: string;
  /**
   * The help request it answers.
   */
  helpRequestId: string;
  /**
   * The cook who decided.
   */
  helpRequester: string;
  /**
   * Whether the help comes from the community, the Grandma Avatar or a Chef.
   */
  helpProviderType: HelpProviderType;
  /**
   * The community cook or Chef; absent for the Grandma Avatar.
   */
  helpProvider?: string | null;
  /**
   * Lifecycle status after this event.
   */
  status: HelpStatus;
  /**
   * When the requester decided.
   */
  decidedAt: string;
  /**
   * Link to the help in the Help API.
   */
  helpLink: string;
  /**
   * Link to the help request in the Help API.
   */
  helpRequestLink: string;
}
/**
 * The Grandma Avatar AI's help, in its published language (consumed, not published).
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "GrandmaAvatarHelpProvidedPayload".
 */
export interface GrandmaAvatarHelpProvidedPayload {
  /**
   * Identity the avatar gave its help; becomes the help's identity here.
   */
  helpId: string;
  /**
   * The help request the avatar answers.
   */
  helpRequest: string;
  /**
   * The cook who asked, as the avatar received it.
   */
  helpRequester: string;
  /**
   * Short headline of the avatar's answer.
   */
  answerTitle: string;
  /**
   * Always GRANDMA_AVATAR.
   */
  helpProviderType: "GRANDMA_AVATAR";
  /**
   * The avatar's answer, discriminated by `answerType` (Grandma Avatar AI values).
   */
  answer:
    | GrandmaAvatarPreparationStepExplanation
    | GrandmaAvatarMenuProposal
    | GrandmaAvatarIngredientSubstitute
    | GrandmaAvatarCatastropheMitigation;
}
/**
 * The avatar explains the one recipe step (mapped to topic PREPARATION_STEP).
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "GrandmaAvatarPreparationStepExplanation".
 */
export interface GrandmaAvatarPreparationStepExplanation {
  /**
   * Marks this answer as a preparation step explanation.
   */
  answerType: "PREPARATION_STEP_EXPLANATION";
  /**
   * Same recipe as in the request.
   */
  recipeId: string;
  /**
   * Same step as in the request.
   */
  howToStepId: string;
  /**
   * The explanation.
   */
  description: string;
  /**
   * Links to images that illustrate the step; none when absent.
   *
   * @maxItems 20
   */
  images?: string[];
}
/**
 * The avatar proposes a menu (mapped to topic MENU). Its full shape is specified with the Meal plan
 * increment; until then Cook Assistance refuses it as TopicNotYetSupported.
 *
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "GrandmaAvatarMenuProposal".
 */
export interface GrandmaAvatarMenuProposal {
  /**
   * Marks this answer as a menu proposal.
   */
  answerType: "MENU_PROPOSAL";
}
/**
 * The avatar proposes substitutes for one ingredient (mapped to topic INGREDIENTS). Its full shape is
 * specified with the Ingredients increment; until then Cook Assistance refuses it as TopicNotYetSupported.
 *
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "GrandmaAvatarIngredientSubstitute".
 */
export interface GrandmaAvatarIngredientSubstitute {
  /**
   * Marks this answer as an ingredient substitute.
   */
  answerType: "INGREDIENT_SUBSTITUTE";
}
/**
 * The avatar lists steps to mitigate a kitchen catastrophe (mapped to topic CATASTROPHE). Its full shape
 * is specified with the Catastrophe increment; until then Cook Assistance refuses it as TopicNotYetSupported.
 *
 *
 * This interface was referenced by `CookAssistanceMessageSchemas`'s JSON-Schema
 * via the `definition` "GrandmaAvatarCatastropheMitigation".
 */
export interface GrandmaAvatarCatastropheMitigation {
  /**
   * Marks this answer as catastrophe mitigation.
   */
  answerType: "STEPS_TO_MITIGATE_CATASTROPHE";
}
